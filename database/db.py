"""
Database Manager for Voice-to-Agile MVP.
All database operations using SQLite.
"""
import sqlite3
import json
import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from config.settings import DATABASE_PATH


class DatabaseError(Exception):
    """Custom exception for database errors."""
    pass


class DatabaseManager:
    """
    Manages all database operations for Voice-to-Agile.
    Usage:
        db = DatabaseManager()
        db.init_db()
        db.create_session(session_id)
    Or context manager:
        with DatabaseManager() as db:
            db.create_session(session_id)
    """

    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self._conn = None
        os.makedirs(os.path.dirname(db_path) if os.path.dirname(db_path) else ".", exist_ok=True)

    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def connect(self) -> sqlite3.Connection:
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
            self._conn.row_factory = sqlite3.Row
            self._conn.execute("PRAGMA foreign_keys = ON")
        return self._conn

    @property
    def conn(self) -> sqlite3.Connection:
        return self.connect()

    def close(self):
        if self._conn:
            self._conn.close()
            self._conn = None

    def init_db(self, schema_path: str = None):
        if schema_path is None:
            schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
        if not os.path.exists(schema_path):
            raise DatabaseError(f"Schema file not found: {schema_path}")
        with open(schema_path, 'r') as f:
            schema_sql = f.read()
        self.conn.executescript(schema_sql)
        self.conn.commit()

    # ============== SESSION METHODS ==============
    def create_session(self, session_id: str, raw_input: str = "", input_type: str = "text") -> int:
        try:
            cursor = self.conn.execute(
                "INSERT INTO sessions (session_id, raw_input, input_type) VALUES (?, ?, ?)",
                (session_id, raw_input, input_type)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to create session: {e}")

    def get_session(self, session_id: str) -> Optional[Dict]:
        cursor = self.conn.execute("SELECT * FROM sessions WHERE session_id = ?", (session_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def update_session_stage(self, session_id: str, stage: str):
        self.conn.execute(
            "UPDATE sessions SET current_stage = ?, updated_at = datetime('now') WHERE session_id = ?",
            (stage, session_id)
        )
        self.conn.commit()

    def update_session_status(self, session_id: str, status: str):
        self.conn.execute(
            "UPDATE sessions SET status = ?, updated_at = datetime('now') WHERE session_id = ?",
            (status, session_id)
        )
        self.conn.commit()

    # ============== PROBLEM BRIEF METHODS ==============
    def save_problem_brief(self, session_id: str, pb) -> int:
        try:
            cursor = self.conn.execute(
                """INSERT INTO problem_briefs 
                   (session_id, domain_name, business_entities, user_personas, 
                    functional_areas, constraints, compliance_hints)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (session_id, pb.domain_name,
                 json.dumps(pb.business_entities), json.dumps(pb.user_personas),
                 json.dumps(pb.functional_areas), json.dumps(pb.constraints),
                 json.dumps(pb.compliance_hints))
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save problem brief: {e}")

    def get_problem_brief(self, session_id: str) -> Optional[Dict]:
        cursor = self.conn.execute("SELECT * FROM problem_briefs WHERE session_id = ?", (session_id,))
        row = cursor.fetchone()
        if not row:
            return None
        result = dict(row)
        for field in ['business_entities', 'user_personas', 'functional_areas', 'constraints', 'compliance_hints']:
            result[field] = json.loads(result[field]) if result[field] else []
        return result

    # ============== BACKLOG METHODS ==============
    def save_module(self, session_id: str, module) -> int:
        try:
            cursor = self.conn.execute(
                "INSERT INTO modules (session_id, module_id, name, description) VALUES (?, ?, ?, ?)",
                (session_id, module.module_id, module.name, module.description)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save module: {e}")

    def save_epic(self, module_db_id: int, epic) -> int:
        try:
            cursor = self.conn.execute(
                "INSERT INTO epics (module_id, epic_id, title, description) VALUES (?, ?, ?, ?)",
                (module_db_id, epic.epic_id, epic.title, epic.description)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save epic: {e}")

    def save_story(self, epic_db_id: int, story) -> int:
        try:
            cursor = self.conn.execute(
                """INSERT INTO stories 
                   (epic_id, story_id, title, as_a, i_want, so_that, full_description, priority)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (epic_db_id, story.story_id, story.title,
                 story.as_a, story.i_want, story.so_that,
                 getattr(story, 'full_description', None),
                 getattr(story, 'priority', None))
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save story: {e}")

    def save_backlog_skeleton(self, session_id: str, skeleton) -> Dict:
        stats = {"modules": 0, "epics": 0, "stories": 0}
        for module in skeleton.modules:
            mod_id = self.save_module(session_id, module)
            stats["modules"] += 1
            for epic in module.epics:
                epic_id = self.save_epic(mod_id, epic)
                stats["epics"] += 1
                for story in epic.stories:
                    self.save_story(epic_id, story)
                    stats["stories"] += 1
        return stats

    def get_full_backlog(self, session_id: str) -> Dict:
        modules = []
        module_cursor = self.conn.execute("SELECT * FROM modules WHERE session_id = ?", (session_id,))
        for mod_row in module_cursor:
            mod = dict(mod_row)
            mod["epics"] = []
            epic_cursor = self.conn.execute("SELECT * FROM epics WHERE module_id = ?", (mod["id"],))
            for epic_row in epic_cursor:
                epic = dict(epic_row)
                epic["stories"] = []
                story_cursor = self.conn.execute("SELECT * FROM stories WHERE epic_id = ?", (epic["id"],))
                for story_row in story_cursor:
                    epic["stories"].append(dict(story_row))
                mod["epics"].append(epic)
            modules.append(mod)
        total = sum(len(s) for m in modules for e in m["epics"] for s in [e["stories"]])
        return {"modules": modules, "total_stories": total}

    # ============== AC & TEST METHODS ==============
    def save_acceptance_criteria(self, story_db_id: int, ac) -> int:
        try:
            cursor = self.conn.execute(
                """INSERT INTO acceptance_criteria (story_id, ac_id, given_clause, when_clause, then_clause)
                   VALUES (?, ?, ?, ?, ?)""",
                (story_db_id, ac.ac_id, ac.given, ac.when, ac.then)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save AC: {e}")

    def save_test_scenario(self, story_db_id: int, test) -> int:
        try:
            cursor = self.conn.execute(
                """INSERT INTO test_scenarios (story_id, test_id, name, type, steps, expected_result)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (story_db_id, test.test_id, test.name, test.type,
                 json.dumps(test.steps), test.expected_result)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save test: {e}")

    # ============== COMPLIANCE METHODS ==============
    def save_compliance_mapping(self, session_id: str, mapping) -> int:
        try:
            cursor = self.conn.execute(
                """INSERT INTO compliance_mappings 
                   (session_id, control_id, framework, control_description, coverage, linked_story_ids, rationale)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (session_id, mapping.control_id, mapping.framework,
                 getattr(mapping, 'control_description', ''),
                 getattr(mapping, 'coverage_level', 'partial'),
                 json.dumps(mapping.linked_story_ids),
                 getattr(mapping, 'rationale', ''))
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save compliance mapping: {e}")

    def get_compliance_mappings(self, session_id: str) -> List[Dict]:
        cursor = self.conn.execute("SELECT * FROM compliance_mappings WHERE session_id = ?", (session_id,))
        mappings = []
        for row in cursor:
            mapping = dict(row)
            mapping['linked_story_ids'] = json.loads(mapping['linked_story_ids']) if mapping['linked_story_ids'] else []
            mappings.append(mapping)
        return mappings

    # ============== DEPENDENCY METHODS ==============
    def save_dependency_edge(self, session_id: str, edge) -> int:
        try:
            cursor = self.conn.execute(
                """INSERT INTO dependency_edges (session_id, from_id, to_id, dependency_type, description)
                   VALUES (?, ?, ?, ?, ?)""",
                (session_id, edge.from_id, edge.to_id, edge.dependency_type, edge.description)
            )
            self.conn.commit()
            return cursor.lastrowid
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save dependency: {e}")

    def get_dependencies(self, session_id: str) -> List[Dict]:
        cursor = self.conn.execute("SELECT * FROM dependency_edges WHERE session_id = ?", (session_id,))
        return [dict(row) for row in cursor]

    # ============== TIMING METHODS ==============
    def save_stage_timing(self, session_id: str, stage_name: str, duration: float):
        try:
            self.conn.execute(
                """INSERT OR REPLACE INTO stage_timings (session_id, stage_name, duration_seconds, completed_at)
                   VALUES (?, ?, ?, datetime('now'))""",
                (session_id, stage_name, duration)
            )
            self.conn.commit()
        except sqlite3.Error as e:
            raise DatabaseError(f"Failed to save timing: {e}")


__all__ = ["DatabaseManager", "DatabaseError"]

"""
RTM Excel Export for Voice-to-Agile MVP.
Generates Requirements Traceability Matrix in Excel format.
"""
import os
from typing import Dict, List, Any
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


def export_backlog_to_xlsx(state: Dict, output_path: str = None) -> str:
    """Export complete backlog to Excel RTM format."""
    if output_path is None:
        os.makedirs("data", exist_ok=True)
        output_path = f"data/backlog_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    wb = Workbook()
    
    # ============== SHEET 1: USER STORIES ==============
    ws_stories = wb.active
    ws_stories.title = "User Stories"
    
    header_font = Font(bold=True, color="FFFFFF", size=11)
    header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
    thin_border = Border(
        left=Side(style='thin'), right=Side(style='thin'),
        top=Side(style='thin'), bottom=Side(style='thin')
    )

    story_headers = ["Story ID", "Module", "Epic", "Title", "As a", "I want", "So that",
                     "Priority", "Description"]
    for col, header in enumerate(story_headers, 1):
        cell = ws_stories.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border

    row = 2
    skeleton = state.get("backlog_skeleton")
    expanded = state.get("expanded_stories", [])
    expanded_map = {}
    for es in expanded:
        if hasattr(es, 'story_stub'):
            expanded_map[es.story_stub.story_id] = es

    if skeleton:
        for module in skeleton.modules:
            for epic in module.epics:
                for story in epic.stories:
                    es = expanded_map.get(story.story_id)
                    ws_stories.cell(row=row, column=1, value=story.story_id).border = thin_border
                    ws_stories.cell(row=row, column=2, value=module.name).border = thin_border
                    ws_stories.cell(row=row, column=3, value=epic.title).border = thin_border
                    ws_stories.cell(row=row, column=4, value=story.title).border = thin_border
                    ws_stories.cell(row=row, column=5, value=story.as_a).border = thin_border
                    ws_stories.cell(row=row, column=6, value=story.i_want).border = thin_border
                    ws_stories.cell(row=row, column=7, value=story.so_that).border = thin_border
                    ws_stories.cell(row=row, column=8, value=getattr(es, 'priority', 'should-have') if es else 'should-have').border = thin_border
                    ws_stories.cell(row=row, column=9, value=getattr(es, 'full_description', '') if es else '').border = thin_border
                    row += 1

    # Auto-width
    for col in ws_stories.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws_stories.column_dimensions[col[0].column_letter].width = min(max_len + 2, 50)

    # ============== SHEET 2: ACCEPTANCE CRITERIA ==============
    ws_ac = wb.create_sheet("Acceptance Criteria")
    ac_headers = ["Story ID", "AC ID", "Given", "When", "Then"]
    for col, header in enumerate(ac_headers, 1):
        cell = ws_ac.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border

    row = 2
    for es in expanded:
        if hasattr(es, 'story_stub') and hasattr(es, 'acceptance_criteria'):
            for ac in es.acceptance_criteria:
                ws_ac.cell(row=row, column=1, value=es.story_stub.story_id).border = thin_border
                ws_ac.cell(row=row, column=2, value=ac.ac_id).border = thin_border
                ws_ac.cell(row=row, column=3, value=ac.given).border = thin_border
                ws_ac.cell(row=row, column=4, value=ac.when).border = thin_border
                ws_ac.cell(row=row, column=5, value=ac.then).border = thin_border
                row += 1

    # ============== SHEET 3: TEST SCENARIOS ==============
    ws_tests = wb.create_sheet("Test Scenarios")
    test_headers = ["Story ID", "Test ID", "Name", "Type", "Steps", "Expected Result"]
    for col, header in enumerate(test_headers, 1):
        cell = ws_tests.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border

    row = 2
    for es in expanded:
        if hasattr(es, 'story_stub') and hasattr(es, 'test_scenarios'):
            for ts in es.test_scenarios:
                ws_tests.cell(row=row, column=1, value=es.story_stub.story_id).border = thin_border
                ws_tests.cell(row=row, column=2, value=ts.test_id).border = thin_border
                ws_tests.cell(row=row, column=3, value=ts.name).border = thin_border
                ws_tests.cell(row=row, column=4, value=ts.type).border = thin_border
                ws_tests.cell(row=row, column=5, value="; ".join(ts.steps)).border = thin_border
                ws_tests.cell(row=row, column=6, value=ts.expected_result).border = thin_border
                row += 1

    # ============== SHEET 4: COMPLIANCE MAPPINGS ==============
    ws_comp = wb.create_sheet("Compliance Mappings")
    comp_headers = ["Control ID", "Framework", "Control Name", "Coverage", "Linked Stories", "Rationale"]
    for col, header in enumerate(comp_headers, 1):
        cell = ws_comp.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border

    row = 2
    for mapping in state.get("compliance_mappings", []):
        if hasattr(mapping, 'control_id'):
            ws_comp.cell(row=row, column=1, value=mapping.control_id).border = thin_border
            ws_comp.cell(row=row, column=2, value=mapping.framework).border = thin_border
            ws_comp.cell(row=row, column=3, value=mapping.control_name).border = thin_border
            ws_comp.cell(row=row, column=4, value=mapping.coverage_level).border = thin_border
            ws_comp.cell(row=row, column=5, value=", ".join(mapping.linked_story_ids)).border = thin_border
            ws_comp.cell(row=row, column=6, value=mapping.rationale).border = thin_border
            row += 1

    # ============== SHEET 5: DEPENDENCIES ==============
    ws_deps = wb.create_sheet("Dependencies")
    dep_headers = ["From", "To", "Type", "Description"]
    for col, header in enumerate(dep_headers, 1):
        cell = ws_deps.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.border = thin_border

    row = 2
    dep_graph = state.get("dependency_graph")
    if dep_graph and hasattr(dep_graph, 'edges'):
        for edge in dep_graph.edges:
            ws_deps.cell(row=row, column=1, value=edge.from_id).border = thin_border
            ws_deps.cell(row=row, column=2, value=edge.to_id).border = thin_border
            ws_deps.cell(row=row, column=3, value=edge.dependency_type).border = thin_border
            ws_deps.cell(row=row, column=4, value=edge.description).border = thin_border
            row += 1

    wb.save(output_path)
    return output_path


__all__ = ["export_backlog_to_xlsx"]

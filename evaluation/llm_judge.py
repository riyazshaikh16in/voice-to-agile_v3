"""
LLM-as-Judge for Voice-to-Agile MVP.
Uses GPT-4o-mini to evaluate RAG output quality.
"""
import json
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from config.settings import OPENAI_API_KEY, LLM_MODEL

@dataclass
class EvaluationResult:
    faithfulness: int  # 1-5
    relevance: int     # 1-5
    coherence: int     # 1-5
    groundedness: int  # 1-5
    overall: float
    explanations: Dict[str, str]
    def to_dict(self) -> dict:
        return asdict(self)

JUDGE_PROMPT = """You are an expert evaluator. Score this RAG output on 4 dimensions (1-5 each):

QUERY: {query}
CONTEXT: {context}
ANSWER: {answer}

Respond ONLY with JSON:
{{"faithfulness": 4, "relevance": 5, "coherence": 4, "groundedness": 3,
  "explanations": {{"faithfulness": "...", "relevance": "...", "coherence": "...", "groundedness": "..."}}}}"""

class LLMJudge:
    def __init__(self):
        self.llm = ChatOpenAI(model=LLM_MODEL, temperature=0, api_key=OPENAI_API_KEY)
        self.prompt = ChatPromptTemplate.from_messages([("human", JUDGE_PROMPT)])
        self._cache = {}

    def evaluate(self, query: str, context: str, answer: str, use_cache: bool = True) -> EvaluationResult:
        cache_key = hash((query, context[:100], answer[:100]))
        if use_cache and cache_key in self._cache:
            return self._cache[cache_key]
        chain = self.prompt | self.llm
        response = chain.invoke({"query": query, "context": context[:4000], "answer": answer})
        data = json.loads(response.content)
        result = EvaluationResult(
            faithfulness=data.get("faithfulness", 3), relevance=data.get("relevance", 3),
            coherence=data.get("coherence", 3), groundedness=data.get("groundedness", 3),
            overall=sum([data.get("faithfulness", 3), data.get("relevance", 3),
                        data.get("coherence", 3), data.get("groundedness", 3)]) / 4,
            explanations=data.get("explanations", {})
        )
        self._cache[cache_key] = result
        return result

    def evaluate_batch(self, items: List[Dict[str, str]]) -> List[EvaluationResult]:
        return [self.evaluate(item["query"], item["context"], item["answer"]) for item in items]

_judge_instance = None
def get_judge() -> LLMJudge:
    global _judge_instance
    if _judge_instance is None:
        _judge_instance = LLMJudge()
    return _judge_instance

__all__ = ["EvaluationResult", "LLMJudge", "get_judge"]

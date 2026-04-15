import config
from presidio_analyzer import AnalyzerEngine, AnalyzerEngineProvider
from presidio_analyzer.nlp_engine import TransformersNlpEngine, NlpEngineProvider
from typing import List, Dict


def _build_analyzer():
    # Load NLP engine (Stanford transformer model)
    nlp_provider = NlpEngineProvider(conf_file=config.NLP_ENGINE_CONFIG)
    nlp_engine = nlp_provider.create_engine()

    # Load pattern recognizers from YAML
    from presidio_analyzer.recognizer_registry import RecognizerRegistryProvider
    registry_provider = RecognizerRegistryProvider(
        conf_file=config.RECOGNIZER_CONFIG
    )
    registry = registry_provider.create_recognizer_registry()

    return AnalyzerEngine(
        nlp_engine=nlp_engine,
        registry=registry,
        supported_languages=["en"]
    )

_analyzer = None


def _get_analyzer():
    global _analyzer
    if _analyzer is None:
        _analyzer = _build_analyzer()
    return _analyzer


def detect(page_text: str, page_num: int) -> List[Dict]:
    """
    Detect PHI entities in page text using Presidio.

    Returns list of detected entities with page, type, start, end, score, text.
    """
    analyzer = _get_analyzer()
    results = analyzer.analyze(
        text=page_text,
        entities=config.TARGET_ENTITIES + config.OBSERVE_ONLY_ENTITIES,
        language="en"
    )

    return [
        {
            "page": page_num,
            "entity_type": r.entity_type,
            "start": r.start,
            "end": r.end,
            "score": r.score,
            "text": page_text[r.start:r.end]
        }
        for r in results
        if r.score >= config.CONFIDENCE_THRESHOLD
    ]
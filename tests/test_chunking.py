from app.services.chunking import structure_aware_chunk

def test_structural_split_detects_sections():
    page_text = "Section 1. Definitions.\nThis is the definitions clause text.\nSection 2. Term.\nThis is the term clause text."
    chunks = structure_aware_chunk([page_text])
    labels = [c.section_label for c in chunks]
    assert 'Section 1. Definitions.' in labels
    assert 'Section 2. Term.' in labels
    assert len(chunks) == 2

def test_fixed_size_fallback_when_no_structure():
    chunks = structure_aware_chunk([' '.join(['word'] * 1000)])
    assert len(chunks) > 1 and all(c.section_label is None for c in chunks)

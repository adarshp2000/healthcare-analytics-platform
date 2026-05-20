"""Unit tests for the ETL cleansing logic."""
import pandas as pd
import pytest
from src.etl.cleanse import _icd9_chapter, derive_target


def test_icd9_chapter_diabetes():
    assert _icd9_chapter('250.13') == 'Diabetes'
    assert _icd9_chapter('250') == 'Diabetes'


def test_icd9_chapter_circulatory():
    assert _icd9_chapter('410') == 'Circulatory'
    assert _icd9_chapter('428') == 'Circulatory'


def test_icd9_chapter_external():
    assert _icd9_chapter('E950') == 'External/Supplementary'
    assert _icd9_chapter('V70') == 'External/Supplementary'


def test_icd9_chapter_unknown_handles_none():
    assert _icd9_chapter(None) == 'Unknown'
    assert _icd9_chapter(pd.NA) == 'Unknown'


def test_icd9_chapter_invalid_returns_other():
    assert _icd9_chapter('XYZ') == 'Other'


def test_derive_target_under_30():
    df = pd.DataFrame({'readmitted': ['NO', '<30', '>30', '<30']})
    out = derive_target(df.copy())
    assert out['readmit_30d'].tolist() == [0, 1, 0, 1]

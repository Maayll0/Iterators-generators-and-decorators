import pytest
from collections import Counter

from prg6mygN3148_rnd import qcg, MyPRNG

@pytest.fixture
def deterministic_qcg():
    return qcg(seed=42, a=1, b=2, c=3, m=101)

@pytest.fixture
def my_prng(deterministic_qcg):
    return MyPRNG(gen=deterministic_qcg)

@pytest.fixture
def log_file_path(tmp_path):
    return tmp_path / "test.log"


def test_qcg_sequence(deterministic_qcg):
    # (1 * 42^2 + 2 * 42 + 3) % 101 = (1764 + 84 + 3) % 101 = 1851 % 101 = 33
    assert next(deterministic_qcg) == 33
    # (1 * 33^2 + 2 * 33 + 3) % 101 = (1089 + 66 + 3) % 101 = 1158 % 101 = 47
    assert next(deterministic_qcg) == 47
    # (1 * 47^2 + 2 * 47 + 3) % 101 = (2209 + 94 + 3) % 101 = 2306 % 101 = 84
    assert next(deterministic_qcg) == 84

def test_myprng_next_int(my_prng):
    assert my_prng.next_int() == 33

def test_myprng_next_float(my_prng):
    assert my_prng.next_float() == pytest.approx(33 / 101)

def test_myprng_shuffle_str_is_anagram(my_prng):
    original_str = "Hello, World! Тестовая строка."
    shuffled_str = my_prng.shuffle_str(original_str)
    
    assert len(original_str) == len(shuffled_str)
    assert Counter(original_str) == Counter(shuffled_str)

def test_myprng_shuffle_str_is_deterministic(my_prng):
    original_str = "abcdefg12345"

    expected_shuffled_str = "425egadc1fb3" 
    shuffled_str = my_prng.shuffle_str(original_str)
    assert shuffled_str == expected_shuffled_str

def test_myprng_next_str(my_prng):
    random_str = my_prng.next_str()
    assert 10 <= len(random_str) < 10 + my_prng.maxlen
    assert all(c in my_prng.ALPHABET for c in random_str)
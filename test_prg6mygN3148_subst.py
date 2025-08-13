import pytest
import re
from datetime import datetime
from prg6mygN3148_rnd import MyPRNG, qcg
from prg6mygN3148_subst import shuffle_str_ret

@pytest.fixture(autouse=True)
def reset_buffer():
    MyPRNG.buffer = 0

@pytest.fixture
def prng():
    q = qcg(seed=12345, a=1664525, b=1013904223, c=1, m=2**32)
    return MyPRNG(q)

def test_shuffle_str_consistency(prng):
    s = "test_string"
    shuffled1 = prng.shuffle_str(s)
    MyPRNG.buffer = 0  
    q = qcg(seed=12345, a=1664525, b=1013904223, c=1, m=2**32)
    prng2 = MyPRNG(q)
    shuffled2 = prng2.shuffle_str(s)
    assert shuffled1 == shuffled2

def test_shuffle_str_content():
    q = qcg(seed=54321, a=1664525, b=1013904223, c=1, m=2**32)
    prng = MyPRNG(q)
    s = "abcdef"
    shuffled = prng.shuffle_str(s)
    assert len(shuffled) == len(s)
    assert set(shuffled) == set(s)
    assert shuffled != s

def test_shuffle_str_edge_cases(prng):
    assert prng.shuffle_str("") == ""
    assert prng.shuffle_str("a") == "a"

def test_decorator_function_args(prng, capsys):
    @shuffle_str_ret(prng, log_file=None)
    def test_func(a, b, c):
        return f"{a}-{b}-{c}"

    result = test_func("hello", 42, "world")
    captured = capsys.readouterr()
    err_lines = captured.err.splitlines()
    
    assert len(err_lines) == 3 
    assert "test_func(args=('hello', 42, 'world')" in err_lines[0]
    assert "аргумент hello (args[0]) заменен на" in err_lines[1]
    assert "аргумент world (args[2]) заменен на" in err_lines[2]
    
    parts = result.split('-')
    assert len(parts[0]) == 5
    assert len(parts[2]) == 5
    assert set(parts[0]) == set("hello")
    assert set(parts[2]) == set("world")
    assert parts[1] == "42"

def test_decorator_function_kwargs(prng, tmp_path):
    log_file = tmp_path / "test.log"
    
    @shuffle_str_ret(prng, log_file=str(log_file))
    def test_func(a, b=1, c="default"):
        return f"{a}/{b}/{c}"
    
    result = test_func("start", c="end")
    
    with open(log_file, encoding="utf-8") as f:
        logs = f.read().splitlines()
    
    assert len(logs) == 3
    assert "test_func(args=('start',), kwargs={'c': 'end'})" in logs[0]
    assert "аргумент start (args[0]) заменен на" in logs[1]
    assert "аргумент end (kwargs['c']) заменен на" in logs[2]
    
    parts = result.split('/')
    assert set(parts[0]) == set("start")
    assert parts[1] == "1"
    assert set(parts[2]) == set("end")

def test_decorator_class_methods(prng, capsys):
    @shuffle_str_ret(prng, log_file=None)
    class TestClass:
        def __init__(self, name):
            self.name = name
            
        def process(self, text):
            return text.upper()
            
        def compute(self, a, b="value"):
            return f"{a}+{b}"
    
    obj = TestClass("init_name")
    result = obj.process("test")
    
    captured = capsys.readouterr()
    assert "process(args=(<test_prg6mygN3148_subst.test_decorator_class_methods" in captured.err
    assert "аргумент test (args[1]) заменен на" in captured.err
    assert result != "TEST"
    
    result = obj.compute("data")
    captured = capsys.readouterr()
    assert "аргумент data (args[1]) заменен на" in captured.err

def extract_shuffled(log_line):
    match = re.search(r"заменен на (.+)$", log_line)
    return match.group(1) if match else None

def test_log_call_format(prng, tmp_path):
    log_file = tmp_path / "detailed.log"
    
    @shuffle_str_ret(prng, log_file=str(log_file))
    def sample(a, b, c="default"):
        return len(a) + len(b) + len(c)
    
    sample("xy", b="z", c="abc")
    
    with open(log_file, encoding="utf-8") as f:
        logs = f.read().splitlines()
    
    assert len(logs) == 4  # Вызов + 3 замены
    assert logs[0].startswith(datetime.now().strftime("%d.%m.%y %H:%M:%S"))
    assert "sample(args=('xy',), kwargs={'b': 'z', 'c': 'abc'})" in logs[0]
    assert "-> 6" in logs[0]  # Длина (2+1+3)
    
    shuffled_xy = extract_shuffled(logs[1])
    shuffled_z = extract_shuffled(logs[2])
    shuffled_abc = extract_shuffled(logs[3])
    
    assert shuffled_xy and set(shuffled_xy) == set("xy")
    assert shuffled_z == "z" 
    assert shuffled_abc and set(shuffled_abc) == set("abc")

def test_non_string_args(prng, capsys):
    @shuffle_str_ret(prng, log_file=None)
    def test_func(a, b, c):
        return (a, b, c)
    
    result = test_func(123, [1, 2, 3], {"key": "value"})
    captured = capsys.readouterr()
    
    assert result == (123, [1, 2, 3], {"key": "value"})
    assert "заменен на" not in captured.err 
    assert "test_func(args=(123, [1, 2, 3], {'key': 'value'})" in captured.err
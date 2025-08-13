from collections.abc import Iterator
from abc import ABC, abstractmethod
import string

class PRNGBase(ABC):
    @abstractmethod
    def next_int(self) -> int: ...

    @abstractmethod
    def next_float(self) -> float: ...

    @abstractmethod
    def next_str(self) -> str: ...

    @abstractmethod
    def shuffle_str(self, src: str) -> str: ...

class qcg:
    def __init__(self, *, seed: int, a: int, b: int, c: int, m: int):
        self.state = seed
        self.a = a
        self.b = b
        self.c = c
        self.m = m

    def __iter__(self):
        return self

    def __next__(self):
        self.state = (self.a * self.state**2 + self.b * self.state + self.c) % self.m
        return self.state

class MyPRNG(PRNGBase):

    ALPHABET = string.ascii_letters + string.digits + string.punctuation
    buffer = 0 #для накопления суммы, если модуль меньше, чем длина алфавита
    maxlen = 40

    def __init__(self, gen: Iterator):
        self.gen = iter(gen)

    def next_int(self) -> int:
        return next(self.gen)

    def next_float(self) -> float:
        return next(self.gen) / self.gen.m

    def next_str(self) -> str:
        self.buffer += next(self.gen)
        length = 10 + self.buffer % self.maxlen
        
        string = ''
        for _ in range(length):
            self.buffer = (self.buffer + next(self.gen))%len(self.ALPHABET)
            string += self.ALPHABET[self.buffer]
        return string

    def shuffle_str(self, src: str) -> str:
        char_list = list(src)
        n = len(char_list)
        
        for i in range(n - 1, 0, -1):
            self.buffer = (self.buffer + next(self.gen)) % (i + 1)
            char_list[i], char_list[self.buffer] = char_list[self.buffer], char_list[i]
            
        return "".join(char_list)
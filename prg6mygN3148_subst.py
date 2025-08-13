import sys
from datetime import datetime
import functools 
from prg6mygN3148_rnd import MyPRNG

def _log_message(msg: str, log_file: str):
    if log_file:
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(msg)
    else:
        print(msg, file=sys.stderr, end="")

def shuffle_str_ret(prng: MyPRNG, log_file: str = None):
    def decorator(target):
        if isinstance(target, type):
            for name, method in target.__dict__.items():
                if callable(method) and not name.startswith("__"):
                    setattr(target, name, decorator(method))
            return target

        @functools.wraps(target)
        def wrapper(*args, **kwargs):

            logs = []

            newargs = []
            for i, arg in enumerate(args):
                if isinstance(arg, str):
                    newvalue = prng.shuffle_str(arg)
                    timestamp = datetime.now().strftime("%d.%m.%y %H:%M:%S")
                    logs.append(f"{timestamp} {target.__name__}: аргумент {arg} (args[{i}]) заменен на {newvalue}\n")
                    newargs.append(newvalue)
                else:
                    newargs.append(arg)

            newkwargs = {}
            for k, v in kwargs.items():
                if isinstance(v, str):
                    newvalue = prng.shuffle_str(v)
                    timestamp = datetime.now().strftime("%d.%m.%y %H:%M:%S")
                    logs.append(f"{timestamp} {target.__name__}: аргумент {v} (kwargs['{k}']) заменен на {newvalue}\n")
                    newkwargs[k] = newvalue
                else:
                    newkwargs[k] = v

            result = target(*newargs, **newkwargs)
            
            # Логирование вызова
            timestamp = datetime.now().strftime("%d.%m.%y %H:%M:%S")
            _log_message(f"{timestamp} {target.__name__}(args={args}, kwargs={kwargs}) -> {result}\n", log_file)
            for log in logs:
                _log_message(log, log_file)

            return result
        return wrapper
    return decorator 


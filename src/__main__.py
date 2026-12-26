import sys
from parser import parser
from gui import App


if __name__ == '__main__':

    if len(sys.argv) != 2:
        print("invalid number of arguments passed")
        sys.exit(1)
    elif not sys.argv[1].endswith(".json"):
        print("invalid config file type passed. please, use a valid json")
        sys.exit(1)

    cfg = parser(sys.argv[1])
    if cfg is None:
        print("couldnt find a config file")
        sys.exit(1)

    sys.exit(App(cfg).run())

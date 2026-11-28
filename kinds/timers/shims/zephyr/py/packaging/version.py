def parse(v):
    return tuple(int(x) for x in str(v).split(".") if x.isdigit())

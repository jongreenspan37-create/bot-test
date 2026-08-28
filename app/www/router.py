from scripts.auth import register, login

# Explicit route table: a request can only ever reach a function listed
# here -- unlike a getattr()/globals() lookup, a dict can't accidentally
# expose something else in this file's namespace.
ROUTES = {
    "/api/register": register,
    "/api/login": login,
}


def run_route(path, body, meta):
    func = ROUTES.get(path)
    if func is None:
        raise ValueError(f"unknown endpoint: {path}")
    return func(body, meta)

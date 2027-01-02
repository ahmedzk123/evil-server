class Route:
    def __init__(self, method, path, function):
        self.method = method
        self.path = path
        self.function = function

    def call(self, request):
        if request.method != self.method:
            raise ValueError(f"Method Mismatch: {request.method} != {self.method}")
        elif request.path != self.path:
            raise ValueError(f"Path Mismatch: {request.path} != {self.path}")

        # is post, get, put, delete, patch, options, head, trace, connect all just sort of 
        # promises that callers have to handle while routes are just  function callers (they dont actually enforec e aget, put delte method type)
        # tldr, yes
        try:
            return self.function(request)
        except Exception as e:
            raise ValueError(f"Error in Route Function: {e}")
    # request -> Routes -> run validation of request and middleware -> Route does actual thing
    # note: funtion must handle the full request object 
    # decoding bytes and handling headers
    
class Routes:
    def __init__(self, middleware=None):
        self.routes = {}
        self.middleware = middleware or []
    
    def add_route(self, route):
        key = (route.method, route.path)
        if key in self.routes:
            raise ValueError(f"Route: {route.method}, {route.path} already exists")
        self.routes[key] = route

    # ideally all middleware check rreturn void || ValueError w/ good desc
    def middleware_checks(self, request):
        for middleware_fx in self.middleware: # can we vectorize this? should we vectorize this
            result = middleware_fx(request)

    
    def handle_routing(self, request):
        target_key = (request.method, request.path)

        if target_key in self.routes:
            self.middleware_checks(request)
            target_route = self.routes[target_key]
            return target_route.call(request)
        else:
            raise ValueError(f"Route Not Defined: {target_key}")

            
# rn all function have to decode the body bytes in reuqest + 
# handle the headers since we now pass in full request 
# defined a convert_body in request to allow to handle conversion for each handler


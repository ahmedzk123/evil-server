

class Route:
    def __init__(self, method, path, function):
        self.method = method
        self.path = path
        self.function = function

    def call(self, params):
        return self.function(params)
    # request -> Routes -> run validation of request and middleware -> Route does actual thing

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


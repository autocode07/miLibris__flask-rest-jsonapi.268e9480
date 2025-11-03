# -*- coding: utf-8 -*-

"""Decorators to check headers and method requirements for each Api calls"""

from functools import wraps

from flask import request, make_response, jsonify

from flask_rest_jsonapi.errors import jsonapi_errors


def check_headers(func):
    """Check headers according to jsonapi reference

    :param callable func: the function to decorate
    :return callable: the wrapped function
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Check Content-Type header for requests with content
        if request.method in ('POST', 'PATCH', 'PUT') and request.data:
            content_type = request.headers.get('Content-Type', '')
            if content_type != 'application/vnd.api+json':
                error = {
                    'status': '415',
                    'detail': 'Content-Type header must be application/vnd.api+json',
                    'title': 'Unsupported Media Type'
                }
                return make_response(jsonify({'errors': [error]}), 415)
        
        # Check Accept header if present
        accept_header = request.headers.get('Accept')
        if accept_header and accept_header != '*/*':
            # Split by comma and check if any acceptable type matches
            acceptable_types = [t.strip() for t in accept_header.split(',')]
            valid_types = ['application/vnd.api+json', 'application/*', '*/*']
            
            if not any(
                accepted_type in valid_types or 
                accepted_type.startswith('application/vnd.api+json') 
                for accepted_type in acceptable_types
            ):
                error = {
                    'status': '406',
                    'detail': 'Accept header must be application/vnd.api+json',
                    'title': 'Not Acceptable'
                }
                return make_response(jsonify({'errors': [error]}), 406)
        
        return func(*args, **kwargs)
    return wrapper


def check_method_requirements(func):
    """Check methods requirements

    :param callable func: the function to decorate
    :return callable: the wrapped function
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        error_message = "You must provide {error_field} in {cls} to get access to the default {method} method"
        error_data = {'cls': args[0].__class__.__name__, 'method': request.method.lower()}

        if request.method != 'DELETE':
            if not hasattr(args[0], 'schema'):
                error_data.update({'error_field': 'a schema class'})
                raise Exception(error_message.format(**error_data))

        return func(*args, **kwargs)
    return wrapper

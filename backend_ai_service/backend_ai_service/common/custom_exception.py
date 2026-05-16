import sys
import traceback

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
from rest_framework.exceptions import ValidationError
from django.core.exceptions import ObjectDoesNotExist
from rest_framework.exceptions import NotAuthenticated
from rest_framework.exceptions import PermissionDenied,NotFound,MethodNotAllowed
from rest_framework.exceptions import APIException


class CustomException(APIException):
    status_code = 400
    default_detail = 'A custom exception occurred.'
    default_code = 'custom_exception'

class CustomException1(Exception):
    def __init__(self, message, data=None):
        self.message = message
        self.data = data
        super().__init__(self.message)
    
    def __str__(self):
        if self.data:
            return f'{self.message} (data: {self.data})'
        return self.message

def custom_exception_handler(exc, context):
    # Call REST framework's default exception handler first, 
    # to get the standard error response.

    request = context.get('request')
    print(request)

    if isinstance(exc, ObjectDoesNotExist):
        msg = str(exc)
        response = Response(
            {
                 "detail": msg
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    elif isinstance(exc, ValidationError):
        error_messages = []
        for field, errors in exc.detail.items():
            error_messages.append({
                    'field': field,
                    'message':errors,
                })
        msg = error_messages

        response = Response(
            {
                 "detail": msg
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    elif isinstance(exc, NotAuthenticated):
        print(exc)
        msg = str(exc)
        response = Response(
            {
                 "detail": msg
            },
            status=status.HTTP_401_UNAUTHORIZED
        )

    elif isinstance(exc, PermissionDenied):
        print(exc)
        msg = str(exc)
        response = Response(
            {
                 "detail": msg
            },
            status=status.HTTP_403_FORBIDDEN
        )

    elif isinstance(exc, NotFound):
        print(exc)
        msg = str(exc)
        if msg == 'Invalid page.':
            response = Response(
                {
                     "detail": 'Page not found'
                },
                status=status.HTTP_404_NOT_FOUND
            )
        else:  
            response = Response(
                {
                     "status": "Failed", 
                     "message": msg
                },
                status=status.HTTP_400_BAD_REQUEST
            )
    elif isinstance(exc, MethodNotAllowed):

        msg = str(exc)



        response = Response(

            {

                "status": "Failed", 

                "message": msg

            },

            status=status.HTTP_405_METHOD_NOT_ALLOWED

        ) 
    elif isinstance(exc, CustomException):
        print(exc)
        msg = str(exc)
    


        response = Response(
            {
                "status": "Failed", 
                "message": msg
            },
            status=status.HTTP_400_BAD_REQUEST
        )   
    elif isinstance(exc, CustomException1):
        print(exc)
        # msg = str(exc)
    
        response = Response(
            {
                "status": "Failed", 
                "message": exc.message,
                "data": exc.data
            },
            status=status.HTTP_400_BAD_REQUEST
        )    
    else:
        exc_type, exc_value, exc_traceback = sys.exc_info()
        err = "\n".join(traceback.format_exception(*sys.exc_info()))
        print(err)
        msg = err
        print(str(exc))
        response = Response(
            {
                 "detail": str(exc)
            },
            status=status.HTTP_400_BAD_REQUEST
        )

    return response



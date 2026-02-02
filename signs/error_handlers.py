"""
Custom error handlers for the sign language generator.
"""
import logging
from django.shortcuts import render
from django.http import HttpResponseNotFound, HttpResponseServerError
from django.template import TemplateDoesNotExist

logger = logging.getLogger(__name__)


def handler404(request, exception):
    """
    Custom 404 error handler.
    
    Args:
        request: The HTTP request object
        exception: The exception that caused the 404
        
    Returns:
        HttpResponseNotFound with custom template
    """
    logger.warning(f"404 error: {request.path} - {exception}")
    
    try:
        return render(request, '404.html', {
            'request_path': request.path,
            'exception': str(exception)
        }, status=404)
    except TemplateDoesNotExist:
        # Fallback if custom template doesn't exist
        return HttpResponseNotFound('<h1>Page Not Found</h1>')


def handler500(request):
    """
    Custom 500 error handler.
    
    Args:
        request: The HTTP request object
        
    Returns:
        HttpResponseServerError with custom template
    """
    logger.error(f"500 error on {request.path}")
    
    try:
        return render(request, '500.html', {
            'request_path': request.path
        }, status=500)
    except TemplateDoesNotExist:
        # Fallback if custom template doesn't exist
        return HttpResponseServerError('<h1>Server Error</h1>')


def handler403(request, exception):
    """
    Custom 403 error handler.
    
    Args:
        request: The HTTP request object
        exception: The exception that caused the 403
        
    Returns:
        HttpResponseForbidden with custom template
    """
    logger.warning(f"403 error: {request.path} - {exception}")
    
    try:
        return render(request, '403.html', {
            'request_path': request.path,
            'exception': str(exception)
        }, status=403)
    except TemplateDoesNotExist:
        # Fallback if custom template doesn't exist
        from django.http import HttpResponseForbidden
        return HttpResponseForbidden('<h1>Access Forbidden</h1>')


def handler400(request, exception):
    """
    Custom 400 error handler.
    
    Args:
        request: The HTTP request object
        exception: The exception that caused the 400
        
    Returns:
        HttpResponseBadRequest with custom template
    """
    logger.warning(f"400 error: {request.path} - {exception}")
    
    try:
        return render(request, '400.html', {
            'request_path': request.path,
            'exception': str(exception)
        }, status=400)
    except TemplateDoesNotExist:
        # Fallback if custom template doesn't exist
        from django.http import HttpResponseBadRequest
        return HttpResponseBadRequest('<h1>Bad Request</h1>')
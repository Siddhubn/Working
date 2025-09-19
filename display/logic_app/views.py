from django.shortcuts import render
from django.http import HttpResponseRedirect
from django.urls import reverse

def home(request):
    """
    Renders the main homepage where users can upload documents.
    """
    return render(request, 'logic_app/home.html')

def analyze(request):
    """
    Handles the document analysis request.
    This is a placeholder that simulates analysis and redirects to the output page.
    """
    if request.method == 'POST':
        # In a real application, you would handle the uploaded file here.
        # For now, we just redirect to the results page.
        return HttpResponseRedirect(reverse('output:document_generation'))

    # If accessed via GET, just show the home page again.
    return HttpResponseRedirect(reverse('logic_app:home'))

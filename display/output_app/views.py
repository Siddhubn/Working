from django.shortcuts import render
from django.contrib.auth.decorators import login_required

def document_generation_view(request):
    """
    Renders the page for viewing analysis and generating documents.
    This view uses placeholder data to demonstrate the UI.
    """
    context = {
        'case_summary': "The case involves a property dispute between two parties regarding ownership and boundary lines. The petitioner claims encroachment by the respondent, while the respondent asserts rightful ownership based on historical documents. The core issue revolves around the interpretation of a 1982 land survey map versus an ancestral deed from 1950.",
        'key_facts': [
            "Dispute initiated in early 2018 over a 10-foot strip of land.",
            "Petitioner presented certified land survey documents from 1982.",
            "Respondent presented a notarized ancestral deed from 1950.",
            "Multiple local council meetings failed to yield a resolution."
        ],
        'legal_sections': [
            "Civil Procedure Code, 1908 - Section 26 (Institution of suits)",
            "Land Revenue Act - Section 135 (Presumption of accuracy of entries)",
            "Indian Evidence Act, 1872 - Section 90 (Presumption as to documents thirty years old)"
        ],
        'similar_cases': [
            {'case_id': 'CIVIL2021-00123', 'outcome': 'In favor of petitioner', 'similarity': '92%'},
            {'case_id': 'CIVIL2019-07890', 'outcome': 'Dismissed', 'similarity': '88%'},
            {'case_id': 'CIVIL2022-04567', 'outcome': 'Settled out of court', 'similarity': '85%'},
        ],
        'suggested_documents': [
            {'name': 'Affidavit of Facts', 'icon': 'M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z' },
            {'name': 'Right to Information (RTI)', 'icon': 'M10.5 1.5H8.25A2.25 2.25 0 006 3.75v16.5a2.25 2.25 0 002.25 2.25h7.5A2.25 2.25 0 0018 20.25V3.75a2.25 2.25 0 00-2.25-2.25H13.5m-3 0V3h3V1.5m-3 0h3m-3 18.75h3' },
            {'name': 'Legal Notice to Respondent', 'icon': 'M12 9v3.75m-9.303 3.376c-.866 1.5.217 3.374 1.948 3.374h14.71c1.73 0 2.813-1.874 1.948-3.374L13.949 3.378c-.866-1.5-3.032-1.5-3.898 0L2.697 16.126zM12 15.75h.007v.008H12v-.008z' }
        ]
    }
    return render(request, 'output_app/document_generation.html', context)


# This decorator ensures that only authenticated users can access this view.
# If a non-logged-in user tries to access it, they will be redirected to the login page.
@login_required
def dashboard_view(request):
    """
    Renders the main user dashboard page.
    """
    # The render function takes the request and the path to the template.
    # It will pass the request context (including the logged-in user) to the template.
    return render(request, 'output_app/dashboard.html')



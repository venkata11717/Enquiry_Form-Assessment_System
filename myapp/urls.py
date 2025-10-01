from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth.views import LogoutView
from . import views
#from .views import view_assessment

urlpatterns = [
    path('', views.internship_enquiry_view, name='internship_form'),  #  Use the correct view function
    path('admin-login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('delete/<int:form_id>/', views.delete_submission, name='delete_submission'),
    path('logout/', LogoutView.as_view(next_page='login'), name='logout'),
       

    #----assesment_urls
    path('assessments/', views.assessment_list, name='assessment_list'),
    path('assessments/create/', views.assessment_create, name='assessment_create'),
    #----options urls
    path('assessment/<uuid:pk>/edit/', views.edit_assessment, name='edit_assessment'),
    path('assessment/<uuid:pk>/delete/', views.delete_assessment, name='delete_assessment'),
    #----download xl path
    path('download/all/', views.download_all_assessments, name='download_all_assessments'),
    path('download/student/<path:trainee_name>/', views.download_single_assessment, name='download_single_assessment'),

] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .forms import LoginForm, CustomPasswordResetForm, CustomSetPasswordForm

urlpatterns = [
    path('', views.home, name='home'),
    path('building/add/', views.add_building, name='add_building'),
    path('building/<int:pk>/', views.building_detail, name='building_detail'),
    path('building/<int:pk>/review/', views.add_review, name='add_review'),
    path('building/<int:pk>/question/', views.add_question, name='add_question'),
    path('question/<int:question_id>/answer/', views.add_answer, name='add_answer'),
    path('review/<int:review_id>/helpful/', views.toggle_helpful, name='toggle_helpful'),
    path('building/<int:pk>/save/', views.toggle_save, name='toggle_save'),
    path('saved/', views.saved_buildings, name='saved_buildings'),
    path('building/<int:pk>/edit/', views.edit_building, name='edit_building'),
    path('building/<int:pk>/delete/', views.delete_building, name='delete_building'),
    path('review/<int:review_id>/edit/', views.edit_review, name='edit_review'),
    path('review/<int:review_id>/delete/', views.delete_review, name='delete_review'),
    # Auth
    path('signup/', views.signup_view, name='signup'),
    path('login/', auth_views.LoginView.as_view(
        template_name='rentals/login.html',
        authentication_form=LoginForm
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),
    path('building/<int:pk>/sold-out/', views.toggle_sold_out, name='toggle_sold_out'),
    path('owner-dashboard/', views.owner_dashboard, name='owner_dashboard'),
    path('owner-dashboard/notif/<int:notif_id>/read/', views.mark_notification_read, name='mark_notification_read'),
    path('owner-dashboard/notif/read-all/', views.mark_all_notifications_read, name='mark_all_notifications_read'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('privacy/', views.privacy_view, name='privacy'),
    path('building/<int:pk>/precheck/', views.request_precheck, name='request_precheck'),
    path('precheck/<int:req_id>/status/', views.precheck_status, name='precheck_status'),
    path('mpesa/callback/', views.mpesa_callback, name='mpesa_callback'),
# Password Reset
    path('password-reset/', auth_views.PasswordResetView.as_view(
        template_name='rentals/password_reset.html',
        form_class=CustomPasswordResetForm
    ), name='password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(
        template_name='rentals/password_reset_done.html'
    ), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='rentals/password_reset_confirm.html',
        form_class=CustomSetPasswordForm
    ), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(
        template_name='rentals/password_reset_complete.html'
    ), name='password_reset_complete'),
]
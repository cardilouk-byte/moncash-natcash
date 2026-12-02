from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('pay/<str:ref>/', views.start_payment, name='start_payment'),
    path('moncash/return/', views.moncash_return, name='moncash_return'),
    path('natcash/return/', views.natcash_return, name='natcash_return'),
    path('natcash/callback/', views.natcash_callback, name='natcash_callback'),
    path('api/status/<str:ref>/', views.payment_status_api, name='payment_status_api'),
]

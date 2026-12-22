from django.urls import path
from . import views

urlpatterns = [

    # HOME
    path('', views.home, name='home'),

    # LOST AND FOUND
    path('lost/', views.lost_item, name='lost'),
    path('found/', views.found_item, name='found'),

    # DELETE
    path('delete/<int:id>/', views.delete_item, name='delete'),
    path('deletefound/<int:id>/', views.delete_found_item, name='deletefound'),

    # EDIT
    path('edit/<int:id>/', views.edit_item, name='edit'),
    path('editfound/<int:id>/', views.edit_found_item, name='editfound'),

    # USER AUTHENTICATION
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),

]
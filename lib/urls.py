from django.urls import path

from . import views

app_name = 'lib'

urlpatterns = [
    path('', views.home, name='home'),
    path('add-book/', views.add_book, name='add_book'),
    path('add_member/', views.add_member, name='add_member'),
    path('borrow/', views.borrow_book, name='borrow_book'),
    path('return/<int:borrow_id>/', views.return_book, name='return_book'),
    path('borrowed/', views.borrowed_list, name='borrowed_list'),

]

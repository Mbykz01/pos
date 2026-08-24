from django.urls import path

from . import views

app_name = 'sales'

urlpatterns = [
    path('till/', views.till, name='till'),
    path('till/add/<int:product_id>/', views.cart_add, name='cart_add'),
    path('till/remove/<int:product_id>/', views.cart_remove, name='cart_remove'),
    path('till/clear/', views.cart_clear, name='cart_clear'),
    path('till/checkout/', views.checkout, name='checkout'),
    path('receipt/<int:pk>/', views.receipt, name='receipt'),
    path('history/', views.sale_history, name='sale_history'),
]

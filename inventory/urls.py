from django.urls import path

from . import views

app_name = 'inventory'

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('add/', views.product_add, name='product_add'),
    path('<int:pk>/', views.product_detail, name='product_detail'),
    path('<int:pk>/edit/', views.product_edit, name='product_edit'),
    path('<int:pk>/restock/', views.product_restock, name='product_restock'),
    path('<int:pk>/delete/', views.product_delete, name='product_delete'),
    path('categories/add/', views.category_add, name='category_add'),
]

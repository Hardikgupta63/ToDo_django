"""
URL configuration for todo_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path

from todoapp.views import change_status, delete_todo, home, login_view, logout_view, signup, update_todo

urlpatterns = [
    path('', home, name='home'),
    path('login/', login_view, name='login'),
    path('signup/', signup, name='signup'),
    path('logout/', logout_view, name='logout'),
    path('todo/<int:todo_id>/edit/', update_todo, name='edit_todo'),
    path('todo/<int:todo_id>/delete/', delete_todo, name='delete_todo'),
    path('todo/<int:todo_id>/status/', change_status, name='change_status'),
    path('admin/', admin.site.urls),
]

"""
URL configuration for backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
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
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    # dit que toutes les routes de l'app users commencent par /api/
    path('api/', include('users.urls')),
    # dit que toutes les routes de l'app atelier commencent aussi par /api/
    path('api/', include('atelier.urls')),
    # dit que toutes les routes de l'app equipe commencent aussi par /api/
    path('api/', include('equipe.urls')),
    # dit que toutes les routes de l'app production commencent aussi par /api/
    path('api/', include('production.urls')),
    # dit que toutes les routes de l'app stock commencent aussi par /api/
    path('api/', include('stock.urls')),
    # dit que toutes les routes de l'app maintenance commencent aussi par /api/
    path('api/', include('maintenance.urls')),
]

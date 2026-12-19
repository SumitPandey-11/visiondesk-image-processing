from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('detection/', views.detection, name='detection'),
    path('detection/run/', views.run_detection, name='run_detection'),
    path('model/status/', views.model_status, name='model_status'),
    path('processing/', views.processing, name='processing'),
    path('processing/upload/', views.upload_processing, name='upload_processing'),
    path('processing/<int:pk>/apply/', views.apply_processing, name='apply_processing'),
    path('processing/<int:pk>/reset/', views.reset_processing, name='reset_processing'),
    path('processing/<int:pk>/save/', views.save_processing, name='save_processing'),
    path('history/', views.history, name='history'),
    path('history/<int:pk>/', views.history_detail, name='history_detail'),
    path('history/<int:pk>/delete/', views.delete_record, name='delete_record'),
    path('history/<int:pk>/download/', views.download, name='download'),
    path('history/<int:pk>/export/csv/', views.export_record, {'kind': 'csv'}, name='export_csv'),
    path('history/<int:pk>/export/json/', views.export_record, {'kind': 'json'}, name='export_json'),
    path('images/<int:pk>/<str:kind>/', views.record_image, name='record_image'),
]

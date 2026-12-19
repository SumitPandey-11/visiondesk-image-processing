from core.services.detector import model_status


def application(request):
    titles = {'dashboard': 'Dashboard', 'detection': 'Object Detection', 'processing': 'Image Processing',
              'history': 'Processing History', 'history_detail': 'History Details'}
    route = request.resolver_match.url_name if request.resolver_match else ''
    return {'model_status': model_status(), 'page_title': titles.get(route, 'VisionDesk')}

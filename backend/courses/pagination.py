from rest_framework.pagination import PageNumberPagination

class CoursePagination(PageNumberPagination):
    """Custom pagination for Course endpoints."""
    page_size = 6
    page_size_query_param = 'page_size'
    max_page_size = 50
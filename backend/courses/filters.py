import django_filters
from .models import Course

class CourseFilter(django_filters.FilterSet):
    """Filter set for Course model."""
    
    # Custom filters
    min_price = django_filters.NumberFilter(field_name="price", lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name="price", lookup_expr='lte')
    title_contains = django_filters.CharFilter(field_name="title", lookup_expr='icontains')
    
    class Meta:
        model = Course
        fields = {
            'title': ['exact', 'icontains'],
            'price': ['exact', 'gte', 'lte'],
        }
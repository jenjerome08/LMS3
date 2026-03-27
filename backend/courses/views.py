from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticatedOrReadOnly
from django_filters import rest_framework as filters
from django.core.cache import cache

from .models import Course
from .serializers import CourseSerializer
from .pagination import CoursePagination
from .exceptions import CourseNotFoundException, CourseAlreadyExistsException
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle


class CourseEnrollmentThrottle(UserRateThrottle):
    rate = '10/min'
class CourseEnrollmentView(APIView):
    throttle_classes = [UserRateThrottle, AnonRateThrottle, CourseEnrollmentThrottle]
    
    def post(self, request):
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CourseListView(APIView):
    """
    Handles listing and creating courses.
    
    GET: List all courses with filtering and pagination
    POST: Create a new course
    """
    serializer_class = CourseSerializer  # ADD THIS LINE
    permission_classes = [IsAuthenticatedOrReadOnly]
    pagination_class = CoursePagination
    
    def get(self, request):
        """Retrieve all courses with filtering and pagination."""
        # Get all courses
        courses = Course.objects.all()
        
        # Apply filters using django-filter
        filter_backend = filters.DjangoFilterBackend()
        filtered_courses = filter_backend.filter_queryset(request, courses, self)
        
        # Apply pagination
        paginator = self.pagination_class()
        paginated_courses = paginator.paginate_queryset(filtered_courses, request)
        
        # Serialize
        serializer = CourseSerializer(paginated_courses, many=True)
        
        # Return paginated response
        return paginator.get_paginated_response(serializer.data)
    
    def post(self, request):
        """Create a new course."""
        # Check if course already exists
        title = request.data.get('title')
        if title and Course.objects.filter(title__iexact=title).exists():
            raise CourseAlreadyExistsException()
        
        # Validate and save
        serializer = CourseSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            
            # Clear cache
            cache.delete('courses_list')
            
            return Response(
                serializer.data, 
                status=status.HTTP_201_CREATED
            )
        
        return Response(
            serializer.errors, 
            status=status.HTTP_400_BAD_REQUEST
        )


class CourseDetailView(APIView):
    """
    Handles retrieving, updating, and deleting single courses.
    
    GET: Retrieve a specific course
    PUT: Update a specific course
    DELETE: Delete a specific course
    """
    serializer_class = CourseSerializer  # ADD THIS LINE
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_object(self, pk):
        """Helper method to get course or raise 404."""
        try:
            return Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            raise CourseNotFoundException()
    
    def get(self, request, pk):
        """Retrieve a specific course by ID."""
        course = self.get_object(pk)
        
        # Check cache
        cache_key = f'course_{pk}'
        cached_data = cache.get(cache_key)
        
        if cached_data:
            return Response(cached_data)
        
        # Serialize and cache
        serializer = CourseSerializer(course)
        cache.set(cache_key, serializer.data, timeout=300)
        
        return Response(serializer.data)
    
    def put(self, request, pk):
        """Update a specific course."""
        course = self.get_object(pk)
        
        # Check for title conflict
        new_title = request.data.get('title')
        if new_title and new_title != course.title:
            if Course.objects.filter(title__iexact=new_title).exists():
                raise CourseAlreadyExistsException()
        
        # Validate and update
        serializer = CourseSerializer(course, data=request.data)
        if serializer.is_valid():
            serializer.save()
            
            # Clear caches
            cache.delete('courses_list')
            cache.delete(f'course_{pk}')
            
            return Response(serializer.data)
        
        return Response(
            serializer.errors, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    def delete(self, request, pk):
        """Delete a specific course."""
        course = self.get_object(pk)
        course.delete()
        
        # Clear caches
        cache.delete('courses_list')
        cache.delete(f'course_{pk}')
        
        return Response(
            {"message": "Course deleted successfully"},
            status=status.HTTP_204_NO_CONTENT
        )
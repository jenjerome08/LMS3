from rest_framework.exceptions import APIException
from rest_framework import status

class CourseNotFoundException(APIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Course not found"
    default_code = "course_not_found"

class CourseAlreadyExistsException(APIException):
    status_code = status.HTTP_409_CONFLICT
    default_detail = "Course with this title already exists"
    default_code = "course_already_exists"
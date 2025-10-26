import pytest
from model_bakery import baker
from rest_framework.test import APIClient
from django.urls import reverse

from students.models import Course, Student


@pytest.fixture
def api_client():
    """Фикстура для API клиента."""
    return APIClient()


@pytest.fixture
def course_factory():
    """Фикстура для фабрики курсов."""
    def factory(**kwargs):
        return baker.make('students.Course', **kwargs)
    return factory


@pytest.fixture
def student_factory():
    """Фикстура для фабрики студентов."""
    def factory(**kwargs):
        return baker.make('students.Student', **kwargs)
    return factory


@pytest.mark.django_db
def test_get_first_course(api_client, course_factory):
    """Проверка получения первого курса (retrieve-логика)."""
    # Создаем курс через фабрику
    course = course_factory(name='Python Basics')
    
    # Строим урл и делаем запрос
    url = reverse('courses-detail', args=[course.id])
    response = api_client.get(url)
    
    # Проверяем, что вернулся именно тот курс
    assert response.status_code == 200
    assert response.data['id'] == course.id
    assert response.data['name'] == 'Python Basics'


@pytest.mark.django_db
def test_get_courses_list(api_client, course_factory):
    """Проверка получения списка курсов (list-логика)."""
    # Создаем курсы через фабрику
    course1 = course_factory(name='Course 1')
    course2 = course_factory(name='Course 2')
    
    # Делаем запрос
    url = reverse('courses-list')
    response = api_client.get(url)
    
    # Проверяем результат
    assert response.status_code == 200
    assert len(response.data) == 2
    
    # Проверяем, что вернулись созданные курсы
    course_names = [course['name'] for course in response.data]
    assert 'Course 1' in course_names
    assert 'Course 2' in course_names


@pytest.mark.django_db
def test_filter_courses_by_id(api_client, course_factory):
    """Проверка фильтрации списка курсов по id."""
    # Создаем курсы
    course1 = course_factory(name='Course 1')
    course2 = course_factory(name='Course 2')
    
    # Фильтруем по id первого курса
    url = reverse('courses-list')
    response = api_client.get(url, data={'id': course1.id})
    
    # Проверяем результат
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['id'] == course1.id
    assert response.data[0]['name'] == 'Course 1'


@pytest.mark.django_db
def test_filter_courses_by_name(api_client, course_factory):
    """Проверка фильтрации списка курсов по name."""
    # Создаем курсы
    course1 = course_factory(name='Python Course')
    course2 = course_factory(name='Django Course')
    
    # Фильтруем по имени
    url = reverse('courses-list')
    response = api_client.get(url, data={'name': 'Python Course'})
    
    # Проверяем результат
    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]['name'] == 'Python Course'


@pytest.mark.django_db
def test_create_course(api_client):
    """Тест успешного создания курса."""
    # Подготавливаем данные
    course_data = {
        'name': 'New Course'
    }
    
    # Создаем курс
    url = reverse('courses-list')
    response = api_client.post(url, data=course_data)
    
    # Проверяем результат
    assert response.status_code == 201
    assert response.data['name'] == 'New Course'
    
    # Проверяем, что курс действительно создан в БД
    assert Course.objects.filter(name='New Course').exists()


@pytest.mark.django_db
def test_update_course(api_client, course_factory):
    """Тест успешного обновления курса."""
    # Создаем курс через фабрику
    course = course_factory(name='Old Name')
    
    # Данные для обновления
    update_data = {
        'name': 'Updated Name'
    }
    
    # Обновляем курс
    url = reverse('courses-detail', args=[course.id])
    response = api_client.put(url, data=update_data)
    
    # Проверяем результат
    assert response.status_code == 200
    assert response.data['name'] == 'Updated Name'
    
    # Проверяем, что курс обновлен в БД
    course.refresh_from_db()
    assert course.name == 'Updated Name'


@pytest.mark.django_db
def test_delete_course(api_client, course_factory):
    """Тест успешного удаления курса."""
    # Создаем курс через фабрику
    course = course_factory(name='Course to delete')
    
    # Удаляем курс
    url = reverse('courses-detail', args=[course.id])
    response = api_client.delete(url)
    
    # Проверяем результат
    assert response.status_code == 204
    
    # Проверяем, что курс удален из БД
    assert not Course.objects.filter(id=course.id).exists()


@pytest.mark.django_db
def test_course_with_students(api_client, course_factory, student_factory):
    """Тест курса со студентами."""
    # Создаем студентов
    student1 = student_factory(name='John Doe')
    student2 = student_factory(name='Jane Smith')
    
    # Создаем курс и добавляем студентов
    course = course_factory(name='Course with Students')
    course.students.add(student1, student2)
    
    # Получаем курс
    url = reverse('courses-detail', args=[course.id])
    response = api_client.get(url)
    
    # Проверяем результат
    assert response.status_code == 200
    assert response.data['name'] == 'Course with Students'
    assert len(response.data['students']) == 2
    
    # Исправление: students содержит список ID (целые числа)
    student_ids = response.data['students']  # Это список ID типа [1, 2]
    assert student1.id in student_ids
    assert student2.id in student_ids
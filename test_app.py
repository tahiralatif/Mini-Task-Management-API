import pytest
import json
from app import app, db, User, Task

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    
    with app.test_client() as client:
        with app.app_context():
            db.create_all()
            yield client
            db.drop_all()

@pytest.fixture
def auth_headers(client):
    # Register and login a test user
    client.post('/register', 
                data=json.dumps({'username': 'testuser', 'password': 'testpass'}),
                content_type='application/json')
    
    response = client.post('/login',
                          data=json.dumps({'username': 'testuser', 'password': 'testpass'}),
                          content_type='application/json')
    
    token = json.loads(response.data)['access_token']
    return {'Authorization': f'Bearer {token}'}

class TestAuth:
    def test_register_success(self, client):
        response = client.post('/register',
                              data=json.dumps({'username': 'newuser', 'password': 'newpass'}),
                              content_type='application/json')
        assert response.status_code == 201
        assert b'User created successfully' in response.data

    def test_register_duplicate_username(self, client):
        client.post('/register',
                   data=json.dumps({'username': 'testuser', 'password': 'testpass'}),
                   content_type='application/json')
        
        response = client.post('/register',
                              data=json.dumps({'username': 'testuser', 'password': 'newpass'}),
                              content_type='application/json')
        assert response.status_code == 400
        assert b'Username already exists' in response.data

    def test_login_success(self, client):
        client.post('/register',
                   data=json.dumps({'username': 'testuser', 'password': 'testpass'}),
                   content_type='application/json')
        
        response = client.post('/login',
                              data=json.dumps({'username': 'testuser', 'password': 'testpass'}),
                              content_type='application/json')
        assert response.status_code == 200
        assert 'access_token' in json.loads(response.data)

    def test_login_invalid_credentials(self, client):
        response = client.post('/login',
                              data=json.dumps({'username': 'nonexistent', 'password': 'wrongpass'}),
                              content_type='application/json')
        assert response.status_code == 401
        assert b'Invalid credentials' in response.data

class TestTasks:
    def test_create_task_success(self, client, auth_headers):
        task_data = {
            'title': 'Test Task',
            'description': 'Test Description',
            'status': 'pending'
        }
        
        response = client.post('/tasks',
                              data=json.dumps(task_data),
                              content_type='application/json',
                              headers=auth_headers)
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['title'] == 'Test Task'
        assert data['description'] == 'Test Description'
        assert data['status'] == 'pending'

    def test_create_task_missing_title(self, client, auth_headers):
        task_data = {'description': 'Test Description'}
        
        response = client.post('/tasks',
                              data=json.dumps(task_data),
                              content_type='application/json',
                              headers=auth_headers)
        
        assert response.status_code == 400
        assert b'Title is required' in response.data

    def test_get_tasks(self, client, auth_headers):
        # Create a task first
        task_data = {'title': 'Test Task', 'description': 'Test Description'}
        client.post('/tasks',
                   data=json.dumps(task_data),
                   content_type='application/json',
                   headers=auth_headers)
        
        response = client.get('/tasks', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 1
        assert data[0]['title'] == 'Test Task'

    def test_get_task_by_id(self, client, auth_headers):
        # Create a task first
        task_data = {'title': 'Test Task', 'description': 'Test Description'}
        create_response = client.post('/tasks',
                                     data=json.dumps(task_data),
                                     content_type='application/json',
                                     headers=auth_headers)
        
        task_id = json.loads(create_response.data)['id']
        
        response = client.get(f'/tasks/{task_id}', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['title'] == 'Test Task'

    def test_get_nonexistent_task(self, client, auth_headers):
        response = client.get('/tasks/999', headers=auth_headers)
        assert response.status_code == 404
        assert b'Task not found' in response.data

    def test_update_task(self, client, auth_headers):
        # Create a task first
        task_data = {'title': 'Original Title', 'status': 'pending'}
        create_response = client.post('/tasks',
                                     data=json.dumps(task_data),
                                     content_type='application/json',
                                     headers=auth_headers)
        
        task_id = json.loads(create_response.data)['id']
        
        # Update the task
        update_data = {'title': 'Updated Title', 'status': 'done'}
        response = client.put(f'/tasks/{task_id}',
                             data=json.dumps(update_data),
                             content_type='application/json',
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['title'] == 'Updated Title'
        assert data['status'] == 'done'

    def test_delete_task(self, client, auth_headers):
        # Create a task first
        task_data = {'title': 'Task to Delete'}
        create_response = client.post('/tasks',
                                     data=json.dumps(task_data),
                                     content_type='application/json',
                                     headers=auth_headers)
        
        task_id = json.loads(create_response.data)['id']
        
        # Delete the task
        response = client.delete(f'/tasks/{task_id}', headers=auth_headers)
        assert response.status_code == 200
        assert b'Task deleted successfully' in response.data
        
        # Verify task is deleted
        get_response = client.get(f'/tasks/{task_id}', headers=auth_headers)
        assert get_response.status_code == 404

    def test_filter_tasks_by_status(self, client, auth_headers):
        # Create tasks with different statuses
        client.post('/tasks',
                   data=json.dumps({'title': 'Pending Task', 'status': 'pending'}),
                   content_type='application/json',
                   headers=auth_headers)
        
        client.post('/tasks',
                   data=json.dumps({'title': 'Done Task', 'status': 'done'}),
                   content_type='application/json',
                   headers=auth_headers)
        
        # Filter by status
        response = client.get('/tasks?status=done', headers=auth_headers)
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 1
        assert data[0]['status'] == 'done'

    def test_unauthorized_access(self, client):
        response = client.get('/tasks')
        assert response.status_code == 401
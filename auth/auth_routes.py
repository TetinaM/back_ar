from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models import db, User
from werkzeug.security import generate_password_hash



auth_bp = Blueprint('auth', __name__, url_prefix='/api/auth')
 


@auth_bp.route('/register', methods=['POST'])
def register():
    """
    POST /api/auth/register
    
    Получает данные пользователя и создает новый аккаунт
    
    Требует JSON:
    {
        "email": "user@example.com",
        "username": "john_doe",
        "password": "secure_password",
        "full_name": "John Doe"
    }
    """
    try:
        
        data = request.get_json()
        
        
        if not all(k in data for k in ['email', 'username', 'password']):
            return jsonify({
                'success': False,
                'message': 'Заполните все обязательные поля'
            }), 400
        
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({
                'success': False,
                'message': 'Пользователь с таким email уже существует'
            }), 409
        
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({
                'success': False,
                'message': 'Это имя пользователя уже занято'
            }), 409
        
        
        new_user = User(
            email=data['email'],
            username=data['username'],
            full_name=data.get('full_name', '')
        )
        
        
        new_user.set_password(data['password'])
        
        
        db.session.add(new_user)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Аккаунт успешно создан',
            'user': new_user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({
            'success': False,
            'message': f'Ошибка при регистрации: {str(e)}'
        }), 500




@auth_bp.route('/login', methods=['POST'])
def login():
    """
    POST /api/auth/login
    
    Проверяет учетные данные и возвращает JWT токен
    
    Требует JSON:
    {
        "email": "user@example.com",
        "password": "secure_password"
    }
    """
    try:
        data = request.get_json()
        
        
        if not data.get('email') or not data.get('password'):
            return jsonify({
                'success': False,
                'message': 'Email и пароль обязательны'
            }), 400
        
        
        user = User.query.filter_by(email=data['email']).first()
        
        
        if not user or not user.check_password(data['password']):
            return jsonify({
                'success': False,
                'message': 'Неправильный email или пароль'
            }), 401
        
        
        access_token = create_access_token(identity=str(user.id))
        
        return jsonify({
            'success': True,
            'message': 'Вход успешен',
            'access_token': access_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Ошибка при входе: {str(e)}'
        }), 500




@auth_bp.route('/profile', methods=['GET'])
@jwt_required()  
def get_profile():
    """
    GET /api/auth/profile
    
    Возвращает информацию о текущем пользователе
    Требует: Header "Authorization: Bearer <token>"
    """
    try:
        
        user_id = int(get_jwt_identity())
        
       
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({
                'success': False,
                'message': 'Пользователь не найден'
            }), 404
        
        return jsonify({
            'success': True,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Ошибка: {str(e)}'
        }), 500
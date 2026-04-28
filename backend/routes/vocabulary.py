from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from models import Vocabulary, WordPair, User
import json
import os

vocabulary_bp = Blueprint('vocabulary', __name__)

@vocabulary_bp.route('/', methods=['GET'])
@jwt_required(optional=True)
def get_vocabularies():
    current_user_id = get_jwt_identity()
    
    vocabularies = []
    
    default_vocab = Vocabulary.query.filter_by(is_public=True).first()
    if default_vocab:
        vocabularies.append(default_vocab.to_dict())
    
    if current_user_id:
        user_vocabs = Vocabulary.query.filter_by(user_id=current_user_id).all()
        for vocab in user_vocabs:
            vocabularies.append(vocab.to_dict())
    
    return jsonify({'vocabularies': vocabularies}), 200

@vocabulary_bp.route('/<int:vocab_id>', methods=['GET'])
@jwt_required(optional=True)
def get_vocabulary(vocab_id):
    current_user_id = get_jwt_identity()
    
    vocab = Vocabulary.query.get(vocab_id)
    
    if not vocab:
        return jsonify({'error': 'Vocabulary not found'}), 404
    
    if not vocab.is_public and (not current_user_id or vocab.user_id != current_user_id):
        return jsonify({'error': 'Access denied'}), 403
    
    return jsonify({'vocabulary': vocab.to_dict(include_words=True)}), 200

@vocabulary_bp.route('/', methods=['POST'])
@jwt_required()
def create_vocabulary():
    current_user_id = get_jwt_identity()
    
    if 'file' in request.files:
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
        
        if not file.filename.endswith('.json'):
            return jsonify({'error': 'Only JSON files are allowed'}), 400
        
        try:
            file_content = file.read().decode('utf-8')
            data = json.loads(file_content)
        except Exception as e:
            return jsonify({'error': 'Invalid JSON file'}), 400
    else:
        data = request.get_json()
    
    if not data or 'name' not in data or 'words' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    name = data['name'].strip()
    words = data['words']
    
    if not name:
        return jsonify({'error': 'Vocabulary name is required'}), 400
    
    if not isinstance(words, list) or len(words) == 0:
        return jsonify({'error': 'Words must be a non-empty list'}), 400
    
    if len(words) < 9:
        return jsonify({'error': 'Vocabulary must have at least 9 word pairs (for 6x6 grid)'}), 400
    
    try:
        vocab = Vocabulary(
            name=name,
            user_id=current_user_id,
            is_public=data.get('is_public', False)
        )
        db.session.add(vocab)
        db.session.flush()
        
        for word_data in words:
            if 'english' not in word_data or 'chinese' not in word_data:
                db.session.rollback()
                return jsonify({'error': 'Each word pair must have english and chinese fields'}), 400
            
            wp = WordPair(
                vocabulary_id=vocab.id,
                english=word_data['english'].strip(),
                chinese=word_data['chinese'].strip()
            )
            db.session.add(wp)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Vocabulary created successfully',
            'vocabulary': vocab.to_dict(include_words=True)
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@vocabulary_bp.route('/<int:vocab_id>', methods=['PUT'])
@jwt_required()
def update_vocabulary(vocab_id):
    current_user_id = get_jwt_identity()
    
    vocab = Vocabulary.query.get(vocab_id)
    
    if not vocab:
        return jsonify({'error': 'Vocabulary not found'}), 404
    
    if vocab.user_id != current_user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    
    if data and 'name' in data:
        vocab.name = data['name'].strip()
    
    if data and 'is_public' in data:
        vocab.is_public = data['is_public']
    
    if data and 'words' in data:
        words = data['words']
        if not isinstance(words, list):
            return jsonify({'error': 'Words must be a list'}), 400
        
        WordPair.query.filter_by(vocabulary_id=vocab.id).delete()
        
        for word_data in words:
            if 'english' not in word_data or 'chinese' not in word_data:
                return jsonify({'error': 'Each word pair must have english and chinese fields'}), 400
            
            wp = WordPair(
                vocabulary_id=vocab.id,
                english=word_data['english'].strip(),
                chinese=word_data['chinese'].strip()
            )
            db.session.add(wp)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Vocabulary updated successfully',
        'vocabulary': vocab.to_dict(include_words=True)
    }), 200

@vocabulary_bp.route('/<int:vocab_id>', methods=['DELETE'])
@jwt_required()
def delete_vocabulary(vocab_id):
    current_user_id = get_jwt_identity()
    
    vocab = Vocabulary.query.get(vocab_id)
    
    if not vocab:
        return jsonify({'error': 'Vocabulary not found'}), 404
    
    if vocab.user_id != current_user_id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(vocab)
    db.session.commit()
    
    return jsonify({'message': 'Vocabulary deleted successfully'}), 200

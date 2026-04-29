from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Declaration

declarations = Blueprint('declarations', __name__)

@declarations.route('/my', methods=['GET'])
@login_required
def get_my_declaration():
    declaration = Declaration.get_or_create(current_user.id, 'participation')
    return jsonify(declaration.to_dict())

@declarations.route('/sign', methods=['POST'])
@login_required
def sign_declaration():
    declaration = Declaration.get_or_create(current_user.id, 'participation')
    
    if declaration.is_signed:
        return jsonify({'error': '您已签署过参赛声明'}), 400
    
    signature_ip = request.remote_addr
    declaration.sign(signature_ip)
    
    return jsonify({
        'message': '参赛声明签署成功',
        'declaration': declaration.to_dict()
    })

@declarations.route('/status', methods=['GET'])
@login_required
def get_declaration_status():
    declaration = Declaration.query.filter_by(
        user_id=current_user.id,
        type='participation'
    ).first()
    
    return jsonify({
        'is_signed': declaration.is_signed if declaration else False,
        'signed_time': declaration.signed_time.strftime('%Y-%m-%d %H:%M') if declaration and declaration.signed_time else None
    })

@declarations.route('/check-required', methods=['GET'])
@login_required
def check_declaration_required():
    declaration = Declaration.query.filter_by(
        user_id=current_user.id,
        type='participation'
    ).first()
    
    is_signed = declaration.is_signed if declaration else False
    
    return jsonify({
        'requires_signature': not is_signed,
        'is_signed': is_signed
    })

from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from models import Message, User
from app import db
from sqlalchemy import or_, and_

messages_bp = Blueprint('messages', __name__)

@messages_bp.route('/messages', methods=['GET'])
@login_required
def index():
    # Get all users except current_user to chat with
    users = User.query.filter(User.id != current_user.id).all()
    selected_user_id = request.args.get('user_id', type=int)
    
    selected_user = None
    chat_messages = []
    
    if selected_user_id:
        selected_user = User.query.get(selected_user_id)
        if selected_user:
            # Fetch messages between current_user and selected_user
            chat_messages = Message.query.filter(
                or_(
                    and_(Message.sender_id == current_user.id, Message.receiver_id == selected_user.id),
                    and_(Message.sender_id == selected_user.id, Message.receiver_id == current_user.id)
                )
            ).order_by(Message.timestamp.asc()).all()
            
            # Mark received messages from this user as read
            unread_messages = Message.query.filter_by(sender_id=selected_user.id, receiver_id=current_user.id, is_read=False).all()
            if unread_messages:
                for msg in unread_messages:
                    msg.is_read = True
                db.session.commit()

    return render_template('messages.html', users=users, selected_user=selected_user, chat_messages=chat_messages)

@messages_bp.route('/messages/send', methods=['POST'])
@login_required
def send_message():
    receiver_id = request.form.get('receiver_id', type=int)
    content = request.form.get('content', '').strip()
    
    if not receiver_id or not content:
        flash('Invalid message or recipient.', 'danger')
        return redirect(url_for('messages.index'))

    new_msg = Message(
        sender_id=current_user.id,
        receiver_id=receiver_id,
        content=content
    )
    db.session.add(new_msg)
    db.session.commit()
    
    return redirect(url_for('messages.index', user_id=receiver_id))

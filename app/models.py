from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db


class User(db.Model):
    __tablename__ = 'users'

    id           = db.Column(db.Integer, primary_key=True)
    nombre       = db.Column(db.String(100), nullable=False)
    email        = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    rol          = db.Column(db.String(20), nullable=False)   # 'paciente' | 'nutriologo'
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)

    # Campos exclusivos de paciente
    edad         = db.Column(db.Integer, nullable=True)

    # Campos exclusivos de nutriólogo
    cedula       = db.Column(db.String(50), nullable=True)
    especialidad = db.Column(db.String(100), nullable=True)
    telefono     = db.Column(db.String(20), nullable=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def __repr__(self) -> str:
        return f'<User {self.email} [{self.rol}]>'


class Appointment(db.Model):
    __tablename__ = 'appointments'

    id             = db.Column(db.Integer, primary_key=True)
    patient_id     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    nutriologo_id  = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    fecha          = db.Column(db.Date, nullable=False)
    hora           = db.Column(db.String(5), nullable=False)   # HH:MM
    motivo         = db.Column(db.String(300), nullable=True)
    estado         = db.Column(db.String(20), default='pendiente')  # pendiente | confirmada | cancelada
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)

    patient    = db.relationship('User', foreign_keys=[patient_id],    backref='citas_como_paciente')
    nutriologo = db.relationship('User', foreign_keys=[nutriologo_id], backref='citas_como_nutriologo')

    def __repr__(self) -> str:
        return f'<Appointment {self.patient_id} -> {self.nutriologo_id} [{self.fecha}]>'


class Message(db.Model):
    __tablename__ = 'messages'

    id          = db.Column(db.Integer, primary_key=True)
    sender_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content     = db.Column(db.Text, nullable=False)
    timestamp   = db.Column(db.DateTime, default=datetime.utcnow)
    is_read     = db.Column(db.Boolean, default=False)

    sender   = db.relationship('User', foreign_keys=[sender_id],   backref='mensajes_enviados')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='mensajes_recibidos')

    def __repr__(self) -> str:
        return f'<Message {self.sender_id} -> {self.receiver_id}>'


class BlockedChat(db.Model):
    __tablename__ = 'blocked_chats'

    id            = db.Column(db.Integer, primary_key=True)
    nutriologo_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    paciente_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    blocked_at    = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('nutriologo_id', 'paciente_id', name='uq_block'),)

    def __repr__(self) -> str:
        return f'<BlockedChat nutri={self.nutriologo_id} paciente={self.paciente_id}>'


class NutritionPlan(db.Model):
    __tablename__ = 'nutrition_plans'

    id            = db.Column(db.Integer, primary_key=True)
    nutriologo_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    patient_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    objetivo      = db.Column(db.String(200), nullable=True)
    calorias      = db.Column(db.Integer, nullable=True)        # kcal diarias
    desayuno      = db.Column(db.Text, nullable=True)
    colacion_m    = db.Column(db.Text, nullable=True)           # colación mañana
    comida        = db.Column(db.Text, nullable=True)
    colacion_t    = db.Column(db.Text, nullable=True)           # colación tarde
    cena          = db.Column(db.Text, nullable=True)
    notas         = db.Column(db.Text, nullable=True)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (db.UniqueConstraint('nutriologo_id', 'patient_id', name='uq_plan'),)

    nutriologo = db.relationship('User', foreign_keys=[nutriologo_id], backref='planes_dados')
    patient    = db.relationship('User', foreign_keys=[patient_id],    backref='planes_recibidos')

    def __repr__(self) -> str:
        return f'<NutritionPlan nutri={self.nutriologo_id} paciente={self.patient_id}>'


class VideoConsultation(db.Model):
    __tablename__ = 'video_consultations'

    id            = db.Column(db.Integer, primary_key=True)
    student_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    nutriologo_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    motivo        = db.Column(db.String(300), nullable=True)
    estado        = db.Column(db.String(20), default='pendiente')  # pendiente | confirmada | rechazada | completada
    fecha_solicitud = db.Column(db.DateTime, default=datetime.utcnow)
    sala_id       = db.Column(db.String(60), nullable=True)  # ID único de sala Jitsi

    student    = db.relationship('User', foreign_keys=[student_id],    backref='video_solicitadas')
    nutriologo = db.relationship('User', foreign_keys=[nutriologo_id], backref='video_recibidas')

    def __repr__(self) -> str:
        return f'<VideoConsultation {self.student_id} -> {self.nutriologo_id} [{self.estado}]>'

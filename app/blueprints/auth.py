from datetime import date
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from sqlalchemy import or_, and_
from app.extensions import db
from app.models import User, Appointment, Message, BlockedChat, NutritionPlan, VideoConsultation

auth_bp = Blueprint('auth', __name__)


# ──────────────────────────── INDEX ─────────────────────────────

@auth_bp.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'nutriologo':
            return redirect(url_for('auth.nutri_dashboard'))
        return redirect(url_for('auth.student_dashboard'))
    return redirect(url_for('auth.student_login'))


# ───────────────────────── ESTUDIANTE ────────────────────────────

@auth_bp.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email, rol='paciente').first()
        if user and user.check_password(password):
            session.clear()
            session['user_id'] = user.id
            session['role']    = user.rol
            session['nombre']  = user.nombre
            return redirect(url_for('auth.student_dashboard'))

        flash('Correo o contraseña incorrectos.', 'error')
        return redirect(url_for('auth.student_login'))

    return render_template('student_login.html')


@auth_bp.route('/student/register', methods=['GET', 'POST'])
def student_register():
    if request.method == 'POST':
        nombre   = request.form.get('nombre', '').strip()
        email    = request.form.get('email', '').strip().lower()
        edad     = request.form.get('edad', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm_password', '')

        if not nombre or not email or not password:
            flash('Nombre, correo y contraseña son obligatorios.', 'error')
            return redirect(url_for('auth.student_register'))

        if password != confirm:
            flash('Las contraseñas no coinciden.', 'error')
            return redirect(url_for('auth.student_register'))

        if len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
            return redirect(url_for('auth.student_register'))

        if User.query.filter_by(email=email).first():
            flash('Ya existe una cuenta con ese correo electrónico.', 'error')
            return redirect(url_for('auth.student_register'))

        user = User(
            nombre=nombre,
            email=email,
            edad=int(edad) if edad.isdigit() else None,
            rol='paciente'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('¡Cuenta creada exitosamente! Ya puedes iniciar sesión.', 'success')
        return redirect(url_for('auth.student_login'))

    return render_template('student_register.html')


@auth_bp.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session or session.get('role') != 'paciente':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.student_login'))
    uid = session['user_id']
    user = db.session.get(User, uid)
    total_citas      = Appointment.query.filter_by(patient_id=uid).count()
    citas_pendientes = Appointment.query.filter_by(patient_id=uid, estado='pendiente').count()
    mensajes_nuevos  = Message.query.filter_by(receiver_id=uid, is_read=False).count()
    return render_template('student_dashboard.html', user=user,
                           total_citas=total_citas,
                           citas_pendientes=citas_pendientes,
                           mensajes_nuevos=mensajes_nuevos)


# ───────────────────────── NUTRIÓLOGO ────────────────────────────

@auth_bp.route('/nutri/login', methods=['GET', 'POST'])
def nutri_login():
    if request.method == 'POST':
        email    = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        user = User.query.filter_by(email=email, rol='nutriologo').first()
        if user and user.check_password(password):
            session.clear()
            session['user_id'] = user.id
            session['role']    = user.rol
            session['nombre']  = user.nombre
            return redirect(url_for('auth.nutri_dashboard'))

        flash('Correo o contraseña incorrectos.', 'error')
        return redirect(url_for('auth.nutri_login'))

    return render_template('nutriologo_login.html')


@auth_bp.route('/nutri/register', methods=['GET', 'POST'])
def nutri_register():
    if request.method == 'POST':
        nombre       = request.form.get('nombre', '').strip()
        email        = request.form.get('email', '').strip().lower()
        cedula       = request.form.get('cedula', '').strip()
        especialidad = request.form.get('especialidad', '').strip()
        telefono     = request.form.get('telefono', '').strip()
        password     = request.form.get('password', '')
        confirm      = request.form.get('confirm_password', '')

        if not nombre or not email or not cedula or not password:
            flash('Nombre, correo, cédula y contraseña son obligatorios.', 'error')
            return redirect(url_for('auth.nutri_register'))

        if password != confirm:
            flash('Las contraseñas no coinciden.', 'error')
            return redirect(url_for('auth.nutri_register'))

        if len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
            return redirect(url_for('auth.nutri_register'))

        if User.query.filter_by(email=email).first():
            flash('Ya existe una cuenta con ese correo electrónico.', 'error')
            return redirect(url_for('auth.nutri_register'))

        user = User(
            nombre=nombre,
            email=email,
            cedula=cedula,
            especialidad=especialidad,
            telefono=telefono,
            rol='nutriologo'
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        flash('¡Registro exitoso! Tu cuenta será verificada en 24-48 hrs.', 'success')
        return redirect(url_for('auth.nutri_login'))

    return render_template('nutriologo_register.html')


@auth_bp.route('/nutri/dashboard')
def nutri_dashboard():
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.nutri_login'))
    uid  = session['user_id']
    user = db.session.get(User, uid)
    total_pacientes  = db.session.query(Appointment.patient_id).filter_by(
        nutriologo_id=uid, estado='confirmada'
    ).distinct().count()
    citas_hoy        = Appointment.query.filter_by(
        nutriologo_id=uid, fecha=date.today(), estado='confirmada'
    ).count()
    citas_pendientes = Appointment.query.filter_by(
        nutriologo_id=uid, estado='pendiente'
    ).count()
    mensajes_nuevos  = Message.query.filter_by(receiver_id=uid, is_read=False).count()
    return render_template('nutri_dashboard.html', user=user,
                           total_pacientes=total_pacientes,
                           citas_hoy=citas_hoy,
                           citas_pendientes=citas_pendientes,
                           mensajes_nuevos=mensajes_nuevos)


# ─────────────────────────── LOGOUT ──────────────────────────────

@auth_bp.route('/logout')
def logout():
    role = session.get('role')
    session.clear()
    if role == 'nutriologo':
        return redirect(url_for('auth.nutri_login'))
    return redirect(url_for('auth.student_login'))


# ──────────────────────── CITAS - ESTUDIANTE ─────────────────────

@auth_bp.route('/student/nutriologos')
def lista_nutriologos():
    if 'user_id' not in session or session.get('role') != 'paciente':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.student_login'))
    nutriologos = User.query.filter_by(rol='nutriologo').all()
    return render_template('lista_nutriologos.html', nutriologos=nutriologos)


@auth_bp.route('/student/agendar/<int:nutri_id>', methods=['GET', 'POST'])
def agendar_cita(nutri_id):
    if 'user_id' not in session or session.get('role') != 'paciente':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.student_login'))

    nutriologo = db.session.get(User, nutri_id)
    if not nutriologo or nutriologo.rol != 'nutriologo':
        flash('Nutriólogo no encontrado.', 'error')
        return redirect(url_for('auth.lista_nutriologos'))

    if request.method == 'POST':
        fecha_str = request.form.get('fecha', '').strip()
        hora      = request.form.get('hora', '').strip()
        motivo    = request.form.get('motivo', '').strip()

        if not fecha_str or not hora:
            flash('La fecha y hora son obligatorias.', 'error')
            return redirect(url_for('auth.agendar_cita', nutri_id=nutri_id))

        try:
            fecha = date.fromisoformat(fecha_str)
        except ValueError:
            flash('Fecha no válida.', 'error')
            return redirect(url_for('auth.agendar_cita', nutri_id=nutri_id))

        if fecha < date.today():
            flash('No puedes agendar citas en fechas pasadas.', 'error')
            return redirect(url_for('auth.agendar_cita', nutri_id=nutri_id))

        # Verificar que no exista otra cita en el mismo horario con el mismo nutriólogo
        choque = Appointment.query.filter_by(
            nutriologo_id=nutri_id, fecha=fecha, hora=hora
        ).filter(Appointment.estado != 'cancelada').first()
        if choque:
            flash('Ese horario ya está ocupado. Elige otra hora.', 'error')
            return redirect(url_for('auth.agendar_cita', nutri_id=nutri_id))

        cita = Appointment(
            patient_id=session['user_id'],
            nutriologo_id=nutri_id,
            fecha=fecha,
            hora=hora,
            motivo=motivo
        )
        db.session.add(cita)
        db.session.commit()

        flash('¡Cita agendada exitosamente! Espera la confirmación del nutriólogo.', 'success')
        return redirect(url_for('auth.mis_citas'))

    return render_template('agendar_cita.html', nutriologo=nutriologo, hoy=date.today().isoformat())


@auth_bp.route('/student/citas')
def mis_citas():
    if 'user_id' not in session or session.get('role') != 'paciente':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.student_login'))
    citas = Appointment.query.filter_by(
        patient_id=session['user_id']
    ).order_by(Appointment.fecha.asc(), Appointment.hora.asc()).all()
    return render_template('mis_citas.html', citas=citas)


# ──────────────────────── CITAS - NUTRIÓLOGO ─────────────────────

@auth_bp.route('/nutri/citas')
def citas_nutriologo():
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.nutri_login'))
    citas = Appointment.query.filter_by(
        nutriologo_id=session['user_id']
    ).order_by(Appointment.fecha.asc(), Appointment.hora.asc()).all()
    return render_template('citas_nutriologo.html', citas=citas)


@auth_bp.route('/nutri/citas/<int:cita_id>/estado', methods=['POST'])
def cambiar_estado_cita(cita_id):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.nutri_login'))

    cita = db.session.get(Appointment, cita_id)
    # Solo el nutriólogo asignado puede cambiar el estado
    if not cita or cita.nutriologo_id != session['user_id']:
        flash('No tienes permiso para modificar esta cita.', 'error')
        return redirect(url_for('auth.citas_nutriologo'))

    nuevo_estado = request.form.get('estado')
    if nuevo_estado in ('confirmada', 'cancelada', 'pendiente'):
        cita.estado = nuevo_estado
        db.session.commit()
        flash(f'Cita marcada como {nuevo_estado}.', 'success')

    return redirect(url_for('auth.citas_nutriologo'))


# ─────────────────────── MENSAJERÍA - ESTUDIANTE ─────────────────

@auth_bp.route('/student/mensajes')
def lista_mensajes_estudiante():
    if 'user_id' not in session or session.get('role') != 'paciente':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.student_login'))

    # Solo nutriólogos que confirmaron al menos una cita con este estudiante
    citas_confirmadas = Appointment.query.filter_by(
        patient_id=session['user_id'], estado='confirmada'
    ).all()
    nutri_ids = list({c.nutriologo_id for c in citas_confirmadas})
    nutriologos = User.query.filter(User.id.in_(nutri_ids)).all() if nutri_ids else []

    # IDs de nutriólogos que bloquearon a este estudiante
    bloqueados_ids = {
        b.nutriologo_id for b in BlockedChat.query.filter_by(
            paciente_id=session['user_id']
        ).all()
    }
    return render_template('mensajes_lista_estudiante.html',
                           nutriologos=nutriologos, bloqueados_ids=bloqueados_ids)


@auth_bp.route('/student/mensajes/<int:nutri_id>', methods=['GET', 'POST'])
def chat_estudiante(nutri_id):
    if 'user_id' not in session or session.get('role') != 'paciente':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.student_login'))

    nutriologo = db.session.get(User, nutri_id)
    if not nutriologo or nutriologo.rol != 'nutriologo':
        flash('Nutriólogo no encontrado.', 'error')
        return redirect(url_for('auth.lista_mensajes_estudiante'))

    # Verificar cita confirmada
    cita = Appointment.query.filter_by(
        patient_id=session['user_id'], nutriologo_id=nutri_id, estado='confirmada'
    ).first()
    if not cita:
        flash('Solo puedes chatear con nutriólogos que hayan confirmado tu cita.', 'error')
        return redirect(url_for('auth.lista_mensajes_estudiante'))

    blocked = BlockedChat.query.filter_by(
        nutriologo_id=nutri_id, paciente_id=session['user_id']
    ).first()

    if request.method == 'POST':
        if blocked:
            flash('Este nutriólogo te ha bloqueado.', 'error')
            return redirect(url_for('auth.chat_estudiante', nutri_id=nutri_id))
        content = request.form.get('content', '').strip()
        if content:
            msg = Message(
                sender_id=session['user_id'],
                receiver_id=nutri_id,
                content=content
            )
            db.session.add(msg)
            db.session.commit()
        return redirect(url_for('auth.chat_estudiante', nutri_id=nutri_id))

    mensajes = Message.query.filter(
        or_(
            and_(Message.sender_id == session['user_id'], Message.receiver_id == nutri_id),
            and_(Message.sender_id == nutri_id,           Message.receiver_id == session['user_id'])
        )
    ).order_by(Message.timestamp.asc()).all()

    # Marcar recibidos como leídos
    Message.query.filter_by(
        sender_id=nutri_id, receiver_id=session['user_id'], is_read=False
    ).update({'is_read': True})
    db.session.commit()

    return render_template('chat_estudiante.html',
                           nutriologo=nutriologo, mensajes=mensajes, blocked=blocked)


# ─────────────────────── MENSAJERÍA - NUTRIÓLOGO ─────────────────

@auth_bp.route('/nutri/mensajes')
def lista_mensajes_nutriologo():
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.nutri_login'))

    # Todos los pacientes que tienen al menos una cita confirmada con este nutriólogo
    citas = Appointment.query.filter_by(
        nutriologo_id=session['user_id'], estado='confirmada'
    ).all()
    paciente_ids = list({c.patient_id for c in citas})
    pacientes = User.query.filter(User.id.in_(paciente_ids)).all() if paciente_ids else []

    # Determinar bloqueados por este nutriólogo
    bloqueados_ids = {
        b.paciente_id for b in BlockedChat.query.filter_by(
            nutriologo_id=session['user_id']
        ).all()
    }
    return render_template('mensajes_lista_nutriologo.html',
                           pacientes=pacientes, bloqueados_ids=bloqueados_ids)


@auth_bp.route('/nutri/mensajes/<int:paciente_id>', methods=['GET', 'POST'])
def chat_nutriologo(paciente_id):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.nutri_login'))

    paciente = db.session.get(User, paciente_id)
    if not paciente or paciente.rol != 'paciente':
        flash('Paciente no encontrado.', 'error')
        return redirect(url_for('auth.lista_mensajes_nutriologo'))

    # Verificar cita confirmada
    cita = Appointment.query.filter_by(
        nutriologo_id=session['user_id'], patient_id=paciente_id, estado='confirmada'
    ).first()
    if not cita:
        flash('Solo puedes chatear con pacientes a quienes hayas confirmado una cita.', 'error')
        return redirect(url_for('auth.lista_mensajes_nutriologo'))

    blocked = BlockedChat.query.filter_by(
        nutriologo_id=session['user_id'], paciente_id=paciente_id
    ).first()

    if request.method == 'POST':
        content = request.form.get('content', '').strip()
        if content:
            msg = Message(
                sender_id=session['user_id'],
                receiver_id=paciente_id,
                content=content
            )
            db.session.add(msg)
            db.session.commit()
        return redirect(url_for('auth.chat_nutriologo', paciente_id=paciente_id))

    mensajes = Message.query.filter(
        or_(
            and_(Message.sender_id == session['user_id'], Message.receiver_id == paciente_id),
            and_(Message.sender_id == paciente_id,        Message.receiver_id == session['user_id'])
        )
    ).order_by(Message.timestamp.asc()).all()

    # Marcar recibidos como leídos
    Message.query.filter_by(
        sender_id=paciente_id, receiver_id=session['user_id'], is_read=False
    ).update({'is_read': True})
    db.session.commit()

    return render_template('chat_nutriologo.html',
                           paciente=paciente, mensajes=mensajes, blocked=blocked)


@auth_bp.route('/nutri/mensajes/<int:paciente_id>/bloquear', methods=['POST'])
def bloquear_paciente(paciente_id):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        return redirect(url_for('auth.nutri_login'))

    existe = BlockedChat.query.filter_by(
        nutriologo_id=session['user_id'], paciente_id=paciente_id
    ).first()
    if not existe:
        bloqueo = BlockedChat(nutriologo_id=session['user_id'], paciente_id=paciente_id)
        db.session.add(bloqueo)
        db.session.commit()
        flash('Paciente bloqueado.', 'success')
    return redirect(url_for('auth.chat_nutriologo', paciente_id=paciente_id))


@auth_bp.route('/nutri/mensajes/<int:paciente_id>/desbloquear', methods=['POST'])
def desbloquear_paciente(paciente_id):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        return redirect(url_for('auth.nutri_login'))

    bloqueo = BlockedChat.query.filter_by(
        nutriologo_id=session['user_id'], paciente_id=paciente_id
    ).first()
    if bloqueo:
        db.session.delete(bloqueo)
        db.session.commit()
        flash('Paciente desbloqueado.', 'success')
    return redirect(url_for('auth.chat_nutriologo', paciente_id=paciente_id))


# ────────────────── PLAN NUTRICIONAL - NUTRIÓLOGO ─────────────────

@auth_bp.route('/nutri/planes')
def planes_nutriologo():
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.nutri_login'))
    uid = session['user_id']
    # Solo pacientes con cita confirmada
    citas = Appointment.query.filter_by(nutriologo_id=uid, estado='confirmada').all()
    paciente_ids = list({c.patient_id for c in citas})
    pacientes = User.query.filter(User.id.in_(paciente_ids)).all() if paciente_ids else []
    # Qué pacientes ya tienen plan
    planes_ids = {
        p.patient_id for p in NutritionPlan.query.filter_by(nutriologo_id=uid).all()
    }
    return render_template('planes_lista_nutriologo.html',
                           pacientes=pacientes, planes_ids=planes_ids)


@auth_bp.route('/nutri/planes/<int:paciente_id>', methods=['GET', 'POST'])
def editar_plan(paciente_id):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.nutri_login'))
    uid = session['user_id']
    paciente = db.session.get(User, paciente_id)
    if not paciente or paciente.rol != 'paciente':
        flash('Paciente no encontrado.', 'error')
        return redirect(url_for('auth.planes_nutriologo'))
    # Verificar cita confirmada
    cita = Appointment.query.filter_by(
        nutriologo_id=uid, patient_id=paciente_id, estado='confirmada'
    ).first()
    if not cita:
        flash('Solo puedes crear planes para pacientes con cita confirmada.', 'error')
        return redirect(url_for('auth.planes_nutriologo'))

    # Seguridad: solo el plan de ESTE nutriólogo para ESTE paciente
    plan = NutritionPlan.query.filter_by(
        nutriologo_id=uid, patient_id=paciente_id
    ).first()
    # Defensa extra: si por algún motivo el plan no pertenece a este nutriólogo, bloqueamos
    if plan and plan.nutriologo_id != uid:
        flash('No tienes permisos para acceder a este plan.', 'error')
        return redirect(url_for('auth.planes_nutriologo'))

    if request.method == 'POST':
        datos = {
            'objetivo':   request.form.get('objetivo', '').strip(),
            'calorias':   request.form.get('calorias', '').strip() or None,
            'desayuno':   request.form.get('desayuno', '').strip(),
            'colacion_m': request.form.get('colacion_m', '').strip(),
            'comida':     request.form.get('comida', '').strip(),
            'colacion_t': request.form.get('colacion_t', '').strip(),
            'cena':       request.form.get('cena', '').strip(),
            'notas':      request.form.get('notas', '').strip(),
        }
        if datos['calorias'] is not None:
            try:
                datos['calorias'] = int(datos['calorias'])
            except ValueError:
                datos['calorias'] = None

        if plan:
            for campo, valor in datos.items():
                setattr(plan, campo, valor)
            plan.updated_at = __import__('datetime').datetime.utcnow()
        else:
            plan = NutritionPlan(
                nutriologo_id=uid,
                patient_id=paciente_id,
                **datos
            )
            db.session.add(plan)
        db.session.commit()
        flash('Plan nutricional guardado correctamente.', 'success')
        return redirect(url_for('auth.editar_plan', paciente_id=paciente_id))

    return render_template('plan_editor.html', paciente=paciente, plan=plan)


# ────────────────── PLAN NUTRICIONAL - ESTUDIANTE ─────────────────

@auth_bp.route('/student/plan')
def ver_plan_estudiante():
    if 'user_id' not in session or session.get('role') != 'paciente':
        flash('Debes iniciar sesión para continuar.', 'error')
        return redirect(url_for('auth.student_login'))
    uid = session['user_id']
    # Solo el plan del nutriólogo que le confirmó cita
    cita = Appointment.query.filter_by(
        patient_id=uid, estado='confirmada'
    ).order_by(Appointment.fecha.desc()).first()
    plan = None
    nutriologo = None
    if cita:
        plan = NutritionPlan.query.filter_by(
            nutriologo_id=cita.nutriologo_id, patient_id=uid
        ).first()
        nutriologo = db.session.get(User, cita.nutriologo_id)
    return render_template('plan_estudiante.html', plan=plan, nutriologo=nutriologo)


# ────────────────── PLAN NUTRICIONAL - ELIMINAR ──────────────────

@auth_bp.route('/nutri/planes/<int:paciente_id>/eliminar', methods=['POST'])
def eliminar_plan(paciente_id):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        flash('Acceso restringido.', 'error')
        return redirect(url_for('auth.nutri_login'))
    uid = session['user_id']
    # Solo se puede eliminar el plan que pertenece a ESTE nutriólogo
    plan = NutritionPlan.query.filter_by(nutriologo_id=uid, patient_id=paciente_id).first()
    if plan and plan.nutriologo_id == uid:
        db.session.delete(plan)
        db.session.commit()
        flash('Plan nutricional eliminado correctamente.', 'success')
    else:
        flash('No tienes permisos para eliminar este plan.', 'error')
    return redirect(url_for('auth.planes_nutriologo'))


# ────────────────────────── FARMACIAS ──────────────────────────────

@auth_bp.route('/farmacias')
def farmacias():
    if 'user_id' not in session:
        return redirect(url_for('auth.student_login'))
    from flask import current_app
    api_key = current_app.config.get('GOOGLE_MAPS_API_KEY', '')
    role = session.get('role')
    return render_template('farmacias.html', api_key=api_key, role=role)


# ────────────────────────── VIDEOBIBLIOTECA ────────────────────────

VIDEOS_NUTRICION = [
    {'id': 'iCOjEQzKVmk', 'titulo': '¿Qué es una dieta equilibrada?', 'canal': 'Nutrición con Ciencia'},
    {'id': 'UExHPnbg0tA', 'titulo': 'Alimentación saludable para estudiantes', 'canal': 'NutriConsejos'},
    {'id': 'NJ8BgDTCOtI', 'titulo': 'Cómo leer etiquetas nutricionales', 'canal': 'Come Bien'},
    {'id': 'GcO2yfJuFg4', 'titulo': 'Macronutrientes explicados', 'canal': 'Fitness y Nutrición'},
    {'id': 'tnFbADqQGBc', 'titulo': 'Hidratación: cuánta agua necesitas', 'canal': 'Salud al Día'},
    {'id': 'ZMQGObxjpSc', 'titulo': 'Superalimentos que debes conocer', 'canal': 'Bio Nutrición'},
    {'id': '0M-IkVHAeDU', 'titulo': 'Control de porciones sin contar calorías', 'canal': 'NutriVida'},
    {'id': 'k6OzuGIEltI', 'titulo': 'Mitos de la nutrición desmentidos', 'canal': 'CienciaNutri'},
    {'id': 'bXkbBHVMkTc', 'titulo': 'Alimentación y rendimiento académico', 'canal': 'Estudia y Come Bien'},
    {'id': 'Uf7pJwCkEwA', 'titulo': 'Recetas rápidas y nutritivas', 'canal': 'Chef Nutricionista'},
    {'id': 'nImfAUNF__o', 'titulo': 'Importancia del desayuno', 'canal': 'Desayuna Sano'},
    {'id': 'P4JIqIYQhQw', 'titulo': 'Snacks saludables para el día', 'canal': 'Snack Fit'},
]

@auth_bp.route('/videobiblioteca')
def videobiblioteca():
    if 'user_id' not in session:
        return redirect(url_for('auth.student_login'))
    from flask import current_app
    role = session.get('role')
    yt_key = current_app.config.get('YOUTUBE_API_KEY', '')
    return render_template('videobiblioteca.html', role=role, yt_key=yt_key)


# — API interna: búsqueda YouTube —
@auth_bp.route('/api/youtube-search')
def youtube_search():
    if 'user_id' not in session:
        from flask import jsonify
        return jsonify({'error': 'no autorizado'}), 401
    from flask import current_app, jsonify
    import urllib.request, urllib.parse, json as _json
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify({'items': []})
    api_key = current_app.config.get('YOUTUBE_API_KEY', '')
    if not api_key:
        return jsonify({'error': 'Sin API key configurada'}), 500
    params = urllib.parse.urlencode({
        'part': 'snippet',
        'q': query,
        'type': 'video',
        'maxResults': 12,
        'relevanceLanguage': 'es',
        'safeSearch': 'strict',
        'key': api_key,
    })
    url = f'https://www.googleapis.com/youtube/v3/search?{params}'
    try:
        with urllib.request.urlopen(url, timeout=8) as resp:
            data = _json.loads(resp.read().decode())
        items = [
            {
                'id': item['id']['videoId'],
                'titulo': item['snippet']['title'],
                'canal': item['snippet']['channelTitle'],
                'thumbnail': item['snippet']['thumbnails']['medium']['url'],
            }
            for item in data.get('items', [])
            if item.get('id', {}).get('videoId')
        ]
        return jsonify({'items': items})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


# ─────────────────────── VIDEOCONSULTAS ────────────────────────────

import uuid as _uuid

# — Alumno: ver lista de nutriólogos para solicitar videoconsulta —
@auth_bp.route('/video/solicitar')
def video_solicitar():
    if 'user_id' not in session or session.get('role') != 'paciente':
        return redirect(url_for('auth.student_login'))
    nutriologos = User.query.filter_by(rol='nutriologo').order_by(User.nombre).all()
    return render_template('video_solicitar.html', nutriologos=nutriologos)


# — Alumno: enviar solicitud de videoconsulta a un nutriólogo específico —
@auth_bp.route('/video/solicitar/<int:nutri_id>', methods=['POST'])
def video_solicitar_submit(nutri_id):
    if 'user_id' not in session or session.get('role') != 'paciente':
        return redirect(url_for('auth.student_login'))
    nutri = User.query.filter_by(id=nutri_id, rol='nutriologo').first_or_404()
    motivo = request.form.get('motivo', '').strip()[:300]
    consulta = VideoConsultation(
        student_id=session['user_id'],
        nutriologo_id=nutri_id,
        motivo=motivo or None,
        estado='pendiente',
    )
    db.session.add(consulta)
    db.session.commit()
    flash(f'Solicitud enviada a {nutri.nombre}. Espera confirmación.', 'success')
    return redirect(url_for('auth.video_mis_consultas'))


# — Alumno: lista de sus videoconsultas —
@auth_bp.route('/video/mis-consultas')
def video_mis_consultas():
    if 'user_id' not in session or session.get('role') != 'paciente':
        return redirect(url_for('auth.student_login'))
    consultas = (VideoConsultation.query
                 .filter_by(student_id=session['user_id'])
                 .order_by(VideoConsultation.fecha_solicitud.desc())
                 .all())
    return render_template('video_lista_estudiante.html', consultas=consultas)


# — Nutriólogo: lista de videoconsultas recibidas —
@auth_bp.route('/nutri/video/consultas')
def video_consultas_nutriologo():
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        return redirect(url_for('auth.nutri_login'))
    consultas = (VideoConsultation.query
                 .filter_by(nutriologo_id=session['user_id'])
                 .order_by(VideoConsultation.fecha_solicitud.desc())
                 .all())
    pendientes = sum(1 for c in consultas if c.estado == 'pendiente')
    return render_template('video_lista_nutriologo.html', consultas=consultas, pendientes=pendientes)


# — Nutriólogo: confirmar videoconsulta —
@auth_bp.route('/nutri/video/consultas/<int:cid>/confirmar', methods=['POST'])
def video_confirmar(cid):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        return redirect(url_for('auth.nutri_login'))
    consulta = VideoConsultation.query.filter_by(id=cid, nutriologo_id=session['user_id']).first_or_404()
    if consulta.estado == 'pendiente':
        consulta.estado = 'confirmada'
        consulta.sala_id = f"nutriinst-{cid}-{_uuid.uuid4().hex[:8]}"
        db.session.commit()
        flash('Consulta confirmada. La sala de videollamada ya está disponible.', 'success')
    return redirect(url_for('auth.video_consultas_nutriologo'))


# — Nutriólogo: rechazar videoconsulta —
@auth_bp.route('/nutri/video/consultas/<int:cid>/rechazar', methods=['POST'])
def video_rechazar(cid):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        return redirect(url_for('auth.nutri_login'))
    consulta = VideoConsultation.query.filter_by(id=cid, nutriologo_id=session['user_id']).first_or_404()
    if consulta.estado == 'pendiente':
        consulta.estado = 'rechazada'
        db.session.commit()
        flash('Consulta rechazada.', 'info')
    return redirect(url_for('auth.video_consultas_nutriologo'))


# — Nutriólogo: completar videoconsulta (al salir de la sala) —
@auth_bp.route('/nutri/video/consultas/<int:cid>/completar', methods=['POST'])
def video_completar(cid):
    if 'user_id' not in session or session.get('role') != 'nutriologo':
        return redirect(url_for('auth.nutri_login'))
    consulta = VideoConsultation.query.filter_by(id=cid, nutriologo_id=session['user_id']).first_or_404()
    if consulta.estado == 'confirmada':
        consulta.estado = 'completada'
        db.session.commit()
        flash(f'Consulta con {consulta.student.nombre} marcada como completada.', 'success')
    return redirect(url_for('auth.video_consultas_nutriologo'))


# — Sala de videollamada (ambos roles) —
@auth_bp.route('/video/sala/<int:cid>')
def video_sala(cid):
    if 'user_id' not in session:
        return redirect(url_for('auth.student_login'))
    uid = session['user_id']
    consulta = VideoConsultation.query.get_or_404(cid)
    # Solo participantes pueden entrar
    if uid not in (consulta.student_id, consulta.nutriologo_id):
        flash('No tienes acceso a esta sala.', 'danger')
        return redirect(url_for('auth.index'))
    if consulta.estado != 'confirmada':
        if consulta.estado == 'completada':
            flash('Esta consulta ya fue completada. Puedes solicitar una nueva cuando quieras.', 'info')
        else:
            flash('La videollamada no está disponible aún.', 'warning')
        return redirect(url_for('auth.index'))
    role = session.get('role')
    return render_template('videollamada.html', consulta=consulta, role=role)


from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
import random

# ===========================================================
#  CONFIGURAÇÃO
# ===========================================================

app = Flask(__name__)
app.config['SECRET_KEY'] = 'chave_super_secreta_banco_2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///banco.db'
db = SQLAlchemy(app)


# ===========================================================
#  MODELOS (tabelas do banco de dados)
# ===========================================================

class Usuario(db.Model):
    id          = db.Column(db.Integer, primary_key=True)
    conta       = db.Column(db.String(10), unique=True, nullable=False)
    senha       = db.Column(db.String(200), nullable=False)
    nome        = db.Column(db.String(100), nullable=False)
    cpf         = db.Column(db.String(14),  unique=True, nullable=False)
    saldo       = db.Column(db.Float, default=0.0)
    tipo        = db.Column(db.String(20),  default='comum')

    # --- Cartão de Crédito ---
    cartao_limite = db.Column(db.Float, default=2000.0)  # limite total do cartão
    cartao_usado  = db.Column(db.Float, default=0.0)     # valor da fatura aberta

    # --- Investimentos ---
    inv_cdb     = db.Column(db.Float, default=0.0)   # saldo no CDB
    inv_lci     = db.Column(db.Float, default=0.0)   # saldo no LCI
    inv_tesouro = db.Column(db.Float, default=0.0)   # saldo no Tesouro Direto

    # --- Empréstimo ---
    emp_valor      = db.Column(db.Float, default=0.0)  # valor contratado
    emp_total      = db.Column(db.Float, default=0.0)  # total a pagar (com juros)
    emp_parcelas   = db.Column(db.Integer, default=0)  # número de parcelas
    emp_pagas      = db.Column(db.Integer, default=0)  # parcelas já pagas


class Transacao(db.Model):
    id         = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    descricao  = db.Column(db.String(200), nullable=False)
    valor      = db.Column(db.Float, nullable=False)       # positivo = entrada, negativo = saída
    tipo       = db.Column(db.String(20), nullable=False)  # 'credito', 'debito', 'cartao', 'investimento'
    data       = db.Column(db.String(20), nullable=False)


# ===========================================================
#  FUNÇÕES AUXILIARES
# ===========================================================

def gerar_numero_conta():
    """Gera um número de conta único de 5 dígitos."""
    while True:
        numero = str(random.randint(10000, 99999))
        if not Usuario.query.filter_by(conta=numero).first():
            return numero

def gerar_token(conta):
    """Cria um JWT que expira em 8 horas."""
    payload = {
        'conta': conta,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=8)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm="HS256")

def pegar_usuario_do_token():
    """Lê o token do cabeçalho e devolve o usuário correspondente."""
    auth = request.headers.get('Authorization', '')
    if not auth.startswith('Bearer '):
        return None
    try:
        token = auth.split(' ')[1]
        dados = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        return Usuario.query.filter_by(conta=dados['conta']).first()
    except:
        return None

def usuario_para_dict(user):
    """Converte o objeto usuário para dicionário (JSON)."""
    extrato = (Transacao.query
               .filter_by(usuario_id=user.id)
               .order_by(Transacao.id.desc())
               .limit(20).all())

    return {
        'nome':    user.nome,
        'conta':   user.conta,
        'cpf':     user.cpf,
        'saldo':   user.saldo,
        'tipo':    user.tipo,
        # Cartão
        'cartao':  {'limite': user.cartao_limite, 'usado': user.cartao_usado},
        # Investimentos
        'investimentos': {'CDB': user.inv_cdb, 'LCI': user.inv_lci, 'Tesouro': user.inv_tesouro},
        # Empréstimo
        'emprestimo': {
            'valor':    user.emp_valor,
            'total':    user.emp_total,
            'parcelas': user.emp_parcelas,
            'pagas':    user.emp_pagas,
        },
        # Extrato
        'extrato': [
            {'desc': t.descricao, 'valor': t.valor, 'tipo': t.tipo, 'data': t.data}
            for t in extrato
        ]
    }


# ===========================================================
#  ROTAS
# ===========================================================

@app.route('/')
def index():
    return open('index.html', encoding='utf-8').read()


# --- CADASTRO ---
@app.route('/api/cadastrar', methods=['POST'])
def cadastrar():
    dados = request.json
    if not all([dados.get('nome'), dados.get('cpf'), dados.get('senha')]):
        return jsonify({'success': False, 'message': 'Preencha todos os campos.'}), 400
    if Usuario.query.filter_by(cpf=dados['cpf']).first():
        return jsonify({'success': False, 'message': 'CPF já cadastrado.'}), 409

    novo = Usuario(
        conta=gerar_numero_conta(),
        senha=generate_password_hash(dados['senha']),
        nome=dados['nome'],
        cpf=dados['cpf']
    )
    db.session.add(novo)
    db.session.commit()
    return jsonify({'success': True, 'message': f'Conta criada! Seu número é: {novo.conta}'})


# --- LOGIN ---
@app.route('/api/login', methods=['POST'])
def login():
    dados = request.json
    user = Usuario.query.filter_by(conta=dados.get('conta')).first()
    if user and check_password_hash(user.senha, dados.get('senha', '')):
        return jsonify({'success': True, 'token': gerar_token(user.conta), 'user': usuario_para_dict(user)})
    return jsonify({'success': False, 'message': 'Conta ou senha incorretos.'}), 401


# --- DADOS DO USUÁRIO LOGADO ---
@app.route('/api/dados', methods=['GET'])
def pegar_dados():
    user = pegar_usuario_do_token()
    if not user:
        return jsonify({'message': 'Não autorizado.'}), 401
    return jsonify({'success': True, 'user': usuario_para_dict(user)})


# --- OPERAÇÕES BANCÁRIAS (depósito, saque, pix) ---
@app.route('/api/operacao', methods=['POST'])
def operacao():
    user = pegar_usuario_do_token()
    if not user:
        return jsonify({'message': 'Não autorizado.'}), 401

    dados   = request.json
    tipo_op = dados.get('tipo')
    valor   = float(dados.get('valor', 0))
    agora   = datetime.datetime.now().strftime('%d/%m %H:%M')

    if valor <= 0:
        return jsonify({'success': False, 'message': 'Valor inválido.'}), 400

    if tipo_op == 'deposito':
        user.saldo += valor
        db.session.add(Transacao(usuario_id=user.id, descricao='Depósito', valor=valor, tipo='credito', data=agora))

    elif tipo_op == 'saque':
        if user.saldo < valor:
            return jsonify({'success': False, 'message': 'Saldo insuficiente.'}), 400
        user.saldo -= valor
        db.session.add(Transacao(usuario_id=user.id, descricao='Saque', valor=-valor, tipo='debito', data=agora))

    elif tipo_op == 'transferencia':
        destino = Usuario.query.filter_by(conta=dados.get('destino')).first()
        if not destino:
            return jsonify({'success': False, 'message': 'Conta de destino não encontrada.'}), 404
        if destino.id == user.id:
            return jsonify({'success': False, 'message': 'Não pode transferir para si mesmo.'}), 400
        if user.saldo < valor:
            return jsonify({'success': False, 'message': 'Saldo insuficiente.'}), 400
        user.saldo    -= valor
        destino.saldo += valor
        db.session.add(Transacao(usuario_id=user.id,    descricao=f'PIX → {destino.nome}', valor=-valor, tipo='debito',  data=agora))
        db.session.add(Transacao(usuario_id=destino.id, descricao=f'PIX ← {user.nome}',   valor=valor,  tipo='credito', data=agora))

    else:
        return jsonify({'success': False, 'message': 'Operação inválida.'}), 400

    db.session.commit()
    return jsonify({'success': True, 'user': usuario_para_dict(user)})


# --- CARTÃO DE CRÉDITO ---
@app.route('/api/cartao', methods=['POST'])
def cartao():
    user = pegar_usuario_do_token()
    if not user:
        return jsonify({'message': 'Não autorizado.'}), 401

    dados = request.json
    acao  = dados.get('acao')   # 'compra' ou 'pagar_fatura'
    agora = datetime.datetime.now().strftime('%d/%m %H:%M')

    if acao == 'compra':
        valor = float(dados.get('valor', 0))
        desc  = dados.get('desc', 'Compra no cartão')
        livre = user.cartao_limite - user.cartao_usado

        if valor <= 0:
            return jsonify({'success': False, 'message': 'Valor inválido.'}), 400
        if valor > livre:
            return jsonify({'success': False, 'message': f'Limite insuficiente. Disponível: R$ {livre:.2f}'}), 400

        user.cartao_usado += valor
        db.session.add(Transacao(usuario_id=user.id, descricao=f'Cartão: {desc}', valor=-valor, tipo='cartao', data=agora))

    elif acao == 'pagar_fatura':
        # Paga a fatura completa debitando do saldo
        fatura = user.cartao_usado
        if fatura <= 0:
            return jsonify({'success': False, 'message': 'Fatura já está zerada.'}), 400
        if user.saldo < fatura:
            return jsonify({'success': False, 'message': 'Saldo insuficiente para pagar a fatura.'}), 400

        user.saldo       -= fatura
        user.cartao_usado = 0.0
        db.session.add(Transacao(usuario_id=user.id, descricao='Pagamento da fatura do cartão', valor=-fatura, tipo='debito', data=agora))

    else:
        return jsonify({'success': False, 'message': 'Ação inválida.'}), 400

    db.session.commit()
    return jsonify({'success': True, 'user': usuario_para_dict(user)})


# --- INVESTIMENTOS ---
@app.route('/api/investimento', methods=['POST'])
def investimento():
    user = pegar_usuario_do_token()
    if not user:
        return jsonify({'message': 'Não autorizado.'}), 401

    dados   = request.json
    acao    = dados.get('acao')    # 'aplicar' ou 'resgatar'
    produto = dados.get('produto') # 'CDB', 'LCI' ou 'Tesouro'
    valor   = float(dados.get('valor', 0))
    agora   = datetime.datetime.now().strftime('%d/%m %H:%M')

    if valor <= 0 or produto not in ['CDB', 'LCI', 'Tesouro']:
        return jsonify({'success': False, 'message': 'Dados inválidos.'}), 400

    # Mapeia o produto para o campo correto do banco
    campos = {'CDB': 'inv_cdb', 'LCI': 'inv_lci', 'Tesouro': 'inv_tesouro'}
    campo  = campos[produto]

    if acao == 'aplicar':
        if user.saldo < valor:
            return jsonify({'success': False, 'message': 'Saldo insuficiente.'}), 400
        user.saldo -= valor
        setattr(user, campo, getattr(user, campo) + valor)
        db.session.add(Transacao(usuario_id=user.id, descricao=f'Aplicação {produto}', valor=-valor, tipo='investimento', data=agora))

    elif acao == 'resgatar':
        saldo_inv = getattr(user, campo)
        if saldo_inv < valor:
            return jsonify({'success': False, 'message': f'Saldo insuficiente em {produto}.'}), 400
        setattr(user, campo, saldo_inv - valor)
        user.saldo += valor
        db.session.add(Transacao(usuario_id=user.id, descricao=f'Resgate {produto}', valor=valor, tipo='investimento', data=agora))

    else:
        return jsonify({'success': False, 'message': 'Ação inválida.'}), 400

    db.session.commit()
    return jsonify({'success': True, 'user': usuario_para_dict(user)})


# --- EMPRÉSTIMO ---
@app.route('/api/emprestimo', methods=['POST'])
def emprestimo():
    user = pegar_usuario_do_token()
    if not user:
        return jsonify({'message': 'Não autorizado.'}), 401

    dados = request.json
    acao  = dados.get('acao')  # 'contratar' ou 'pagar_parcela'
    agora = datetime.datetime.now().strftime('%d/%m %H:%M')

    if acao == 'contratar':
        if user.emp_valor > 0:
            return jsonify({'success': False, 'message': 'Já existe um empréstimo ativo.'}), 400

        valor    = float(dados.get('valor', 0))
        parcelas = int(dados.get('parcelas', 12))

        if valor <= 0:
            return jsonify({'success': False, 'message': 'Valor inválido.'}), 400

        # Juros simples: 5% base + 2% por cada 12 parcelas
        taxa_juros = 1.05 + (parcelas / 12) * 0.02
        total      = round(valor * taxa_juros, 2)

        user.saldo          += valor
        user.emp_valor       = valor
        user.emp_total       = total
        user.emp_parcelas    = parcelas
        user.emp_pagas       = 0
        db.session.add(Transacao(usuario_id=user.id, descricao=f'Empréstimo contratado ({parcelas}x)', valor=valor, tipo='credito', data=agora))

    elif acao == 'pagar_parcela':
        if user.emp_valor <= 0:
            return jsonify({'success': False, 'message': 'Nenhum empréstimo ativo.'}), 400

        valor_parcela = round(user.emp_total / user.emp_parcelas, 2)
        if user.saldo < valor_parcela:
            return jsonify({'success': False, 'message': 'Saldo insuficiente para pagar a parcela.'}), 400

        user.saldo     -= valor_parcela
        user.emp_pagas += 1
        db.session.add(Transacao(usuario_id=user.id, descricao=f'Parcela {user.emp_pagas}/{user.emp_parcelas}', valor=-valor_parcela, tipo='debito', data=agora))

        # Se todas as parcelas foram pagas, encerra o empréstimo
        if user.emp_pagas >= user.emp_parcelas:
            user.emp_valor    = 0.0
            user.emp_total    = 0.0
            user.emp_parcelas = 0
            user.emp_pagas    = 0

    else:
        return jsonify({'success': False, 'message': 'Ação inválida.'}), 400

    db.session.commit()
    return jsonify({'success': True, 'user': usuario_para_dict(user)})


# ===========================================================
#  INICIALIZAÇÃO
# ===========================================================

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not Usuario.query.first():
            seed = Usuario(
                conta='10001',
                senha=generate_password_hash('1234'),
                nome='João Silva',
                cpf='111.111.111-11',
                saldo=2500.0
            )
            db.session.add(seed)
            db.session.commit()
            print('>> Conta de exemplo criada: 10001 / senha: 1234')

    app.run(debug=True, port=5000)

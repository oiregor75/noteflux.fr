"""Gera pt/index.html, fr/index.html e en/index.html a partir do index.html em português.

A raiz e /pt/ têm o mesmo conteúdo: a raiz continua valendo para os links já divulgados.

Editar só o index.html (raiz) e as traduções abaixo; depois rodar:  python _fonte/gera.py
Para com erro se algum texto daqui não existir mais na página ou se sobrar texto em português.
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
TEXTOS = [  # português, francês, inglês
    ("NoteFlux: receitas e despesas de todas as unidades", "NoteFlux : recettes et dépenses de toutes les unités", "NoteFlux: income and expenses for every unit"),
    ("Receitas, despesas e vencimentos de todas as unidades da empresa em um só lugar.", "Recettes, dépenses et échéances de toutes les unités de l'entreprise au même endroit.", "Income, expenses and due dates for every unit of the company in one place."),
    ('aria-label="Seções"', 'aria-label="Sections"', 'aria-label="Sections"'),
    (">Lançamentos<", ">Écritures<", ">Entries<"),
    (">Duplicidades<", ">Doublons<", ">Duplicates<"),
    (">Unidades e acessos<", ">Unités et accès<", ">Units and access<"),
    (">Celular<", ">Mobile<", ">Mobile<"),
    (">Ajuda<", ">Aide<", ">Help<"),
    (">Próximas versões<", ">Prochaines versions<", ">Coming next<"),
    (">Entrar<", ">Se connecter<", ">Sign in<"),
    ("O financeiro de todas as unidades em uma única tela", "Les finances de toutes vos unités sur un seul écran", "The finances of all your units on a single screen"),
    ("O NoteFlux reúne receitas, despesas e vencimentos da empresa. Ao entrar, você já vê o que está em atraso e o que vence nos próximos 15 dias.", "NoteFlux réunit les recettes, les dépenses et les échéances de l'entreprise. Dès la connexion, vous voyez ce qui est en retard et ce qui arrive à échéance dans les 15 jours.", "NoteFlux brings together the company's income, expenses and due dates. As soon as you sign in, you see what is overdue and what is due in the next 15 days."),
    ("Conhecer o sistema", "Découvrir le système", "Explore the system"),
    ("Painel do NoteFlux com receitas, despesas, resultado do mês, valores em atraso e gráficos dos últimos seis meses", "Tableau de bord NoteFlux avec recettes, dépenses, résultat du mois, montants en retard et graphiques des six derniers mois", "NoteFlux dashboard with income, expenses, result for the month, overdue amounts and charts for the last six months"),
    ("Encontre qualquer lançamento pelos filtros", "Retrouvez toute écriture grâce aux filtres", "Find any entry with the filters"),
    ("As listas são compactas como uma planilha: rosa para despesas, azul para receitas. O total do filtro aparece sempre no alto.", "Les listes sont compactes comme un tableur : rose pour les dépenses, bleu pour les recettes. Le total filtré s'affiche toujours en haut.", "Lists are as compact as a spreadsheet: pink for expenses, blue for income. The filtered total is always shown at the top."),
    ("Filtros por vencimento, valor, unidade, tipo, banco e pagamento", "Filtres par échéance, montant, unité, type, banque et paiement", "Filters by due date, amount, unit, type, bank and payment"),
    ("Do gráfico do painel direto para a lista já filtrada", "Du graphique du tableau de bord directement à la liste filtrée", "From a dashboard chart straight to the filtered list"),
    ("Clique no título da coluna para ordenar; clique de novo para inverter", "Cliquez sur le titre d'une colonne pour trier ; cliquez à nouveau pour inverser", "Click a column title to sort; click again to reverse"),
    ("Real, dólar ou euro, à escolha de cada empresa", "Réal, dollar ou euro, au choix de chaque entreprise", "Real, dollar or euro, chosen for each company"),
    ("Banco de cada lançamento, com agência e conta cadastradas por empresa", "Banque de chaque écriture, avec agence et compte enregistrés par entreprise", "Bank for each entry, with branch and account registered per company"),
    ("Exportação para a contabilidade, com a conta contábil de fornecedores, clientes e bancos", "Export pour la comptabilité, avec le compte comptable des fournisseurs, clients et banques", "Export for bookkeeping, with the ledger account of suppliers, clients and banks"),
    ("Listagens em CSV, que abre no Excel, e em PDF pronto para imprimir, com a marca da sua empresa", "Listes en CSV, lisible dans Excel, et en PDF prêt à imprimer, au logo de votre entreprise", "Lists in CSV, which opens in Excel, and in print-ready PDF with your company logo"),
    ("Até 5 anexos por lançamento, como nota fiscal, boleto e comprovante", "Jusqu'à 5 pièces jointes par écriture : facture, avis de paiement, justificatif", "Up to 5 attachments per entry, such as invoices, payment slips and receipts"),
    ("Lista de despesas com filtros e linhas alternadas em rosa claro", "Liste des dépenses avec filtres et lignes alternées en rose clair", "Expense list with filters and alternating light pink rows"),
    ("Um aviso antes de pagar a mesma conta duas vezes", "Une alerte avant de payer deux fois la même facture", "A warning before you pay the same bill twice"),
    ("Quando um lançamento tem o mesmo fornecedor e o mesmo valor de outro, e os documentos ou as datas também coincidem, o NoteFlux mostra os dois lado a lado.", "Quand une écriture a le même fournisseur et le même montant qu'une autre, et que les documents ou les dates coïncident aussi, NoteFlux affiche les deux ensemble.", "When an entry has the same supplier and amount as another, and the documents or dates also match, NoteFlux shows the two together."),
    ("O sistema só sugere. Quem decide é você, e confirmar uma duplicidade exige senha e justificativa.", "Le système ne fait que suggérer. C'est vous qui décidez, et confirmer un doublon exige un mot de passe et une justification.", "The system only suggests. You decide, and confirming a duplicate requires a password and a reason."),
    ("Tela com dois lançamentos parecidos da mesma papelaria, para o usuário classificar", "Écran avec deux écritures similaires de la même papeterie, à classer par l'utilisateur", "Screen with two similar entries from the same stationery shop for the user to classify"),
    ("Cada pessoa vê só o que precisa", "Chacun ne voit que ce dont il a besoin", "Each person sees only what they need"),
    ("Matriz, filiais ou empresas do mesmo grupo ficam separadas por unidade. Para olhar várias juntas, crie um cenário. Os acessos são definidos por pessoa.", "Siège, agences ou sociétés d'un même groupe sont séparés par unité. Pour en voir plusieurs ensemble, créez un scénario. Les accès sont définis par personne.", "Head office, branches or companies in the same group are kept apart by unit. To look at several together, create a scenario. Access is set per person."),
    ("<th>Papel</th><th>O que faz</th><th>Onde</th>", "<th>Rôle</th><th>Ce qu'il fait</th><th>Où</th>", "<th>Role</th><th>What they do</th><th>Where</th>"),
    ("<th>Administrador</th>", "<th>Administrateur</th>", "<th>Administrator</th>"),
    ("Lança, edita, exclui e cadastra unidades, cenários e usuários", "Saisit, modifie, supprime et gère les unités, les scénarios et les utilisateurs", "Enters, edits, deletes and manages units, scenarios and users"),
    ("Todas as unidades da empresa", "Toutes les unités de l'entreprise", "All the company's units"),
    ("<th>Operador</th>", "<th>Opérateur</th>", "<th>Operator</th>"),
    ("Lança e edita despesas e receitas, inclui anexos", "Saisit et modifie dépenses et recettes, ajoute des pièces jointes", "Enters and edits expenses and income, adds attachments"),
    ("Unidades liberadas para ele", "Les unités qui lui sont autorisées", "The units allowed to them"),
    ("<th>Leitura</th>", "<th>Lecture seule</th>", "<th>Read only</th>"),
    ("Consulta, baixa anexos e exporta", "Consulte, télécharge les pièces jointes et exporte", "Views, downloads attachments and exports"),
    ("Nada some sem deixar registro", "Rien ne disparaît sans laisser de trace", "Nothing disappears without a record"),
    ("Histórico de alterações", "Historique des modifications", "Change history"),
    ("O sistema guarda quem incluiu, alterou ou excluiu, quando foi e quais eram os valores.", "Le système conserve qui a ajouté, modifié ou supprimé, quand, et quelles étaient les valeurs.", "The system keeps who added, changed or deleted something, when, and what the values were."),
    ("Exclusão sem perda", "Suppression sans perte", "Deletion without loss"),
    ("O lançamento excluído sai das telas, mas continua guardado no banco de dados.", "L'écriture supprimée disparaît des écrans mais reste dans la base de données.", "A deleted entry leaves the screens but stays in the database."),
    ("Cópia de segurança diária", "Sauvegarde quotidienne", "Daily backup"),
    ("Dados e anexos são copiados todos os dias em arquivo criptografado.", "Les données et les pièces jointes sont copiées chaque jour dans un fichier chiffré.", "Data and attachments are copied every day to an encrypted file."),
    ("No computador ou no celular, sem instalar nada", "Sur ordinateur ou sur mobile, sans rien installer", "On a computer or phone, with nothing to install"),
    ("O NoteFlux abre no navegador. No celular, os quadros se reorganizam em coluna e os botões ficam no tamanho do dedo. O menu abre com um toque.", "NoteFlux s'ouvre dans le navigateur. Sur mobile, les blocs se réorganisent en colonne et les boutons s'adaptent au doigt. Le menu s'ouvre d'une seule touche.", "NoteFlux opens in the browser. On a phone, the panels stack up and the buttons are finger-sized. The menu opens with one tap."),
    ("Ficou em dúvida? A ajuda está em todas as telas", "Un doute ? L'aide est sur tous les écrans", "Not sure? Help is on every screen"),
    ("O botão Ajuda abre uma conversa com o suporte e já informa a tela, os filtros e a mensagem de erro. Você acompanha a resposta sem sair do NoteFlux.", "Le bouton Aide ouvre une conversation avec le support et indique déjà l'écran, les filtres et le message d'erreur. Vous suivez la réponse sans quitter NoteFlux.", "The Help button opens a conversation with support and already includes the screen, the filters and the error message. You follow the reply without leaving NoteFlux."),
    ("Perguntas simples, uma de cada vez, para explicar o que aconteceu", "Des questions simples, une à la fois, pour expliquer ce qui s'est passé", "Simple questions, one at a time, to explain what happened"),
    ("Imagens e arquivos junto da mensagem", "Images et fichiers joints au message", "Images and files with your message"),
    ("Manual com o passo a passo de cada tela, dentro do sistema", "Manuel avec les étapes de chaque écran, dans le système", "User manual with steps for each screen, inside the system"),
    ("Perguntas frequentes sugeridas antes de abrir o chamado", "Questions fréquentes proposées avant d'ouvrir le ticket", "Frequently asked questions suggested before you open a ticket"),
    ("Aviso com som quando chega a resposta, e e-mail se você não estiver no sistema", "Alerte sonore à l'arrivée de la réponse, et e-mail si vous n'êtes pas connecté", "Sound alert when the reply arrives, and an email if you are away"),
    ("Avaliação do atendimento no fim", "Évaluation de l'assistance à la fin", "Rate the support at the end"),
    ("Histórico das conversas sempre à mão", "Historique des conversations toujours accessible", "Conversation history always at hand"),
    ("Conversa entre a usuária e o suporte dentro do NoteFlux", "Conversation entre l'utilisatrice et le support dans NoteFlux", "Conversation between the user and support inside NoteFlux"),
    ("Menu que abre em um clique, com até cinco links preferidos no alto da tela", "Menu qui s'ouvre en un clic, avec jusqu'à cinq liens préférés en haut de l'écran", "A menu that opens in one click, with up to five favourite links at the top of the screen"),
    ("Telas em português, francês e inglês", "Écrans en portugais, français et anglais", "Screens in Portuguese, French and English"),
    ("Os mesmos dados e os mesmos acessos em qualquer aparelho", "Les mêmes données et les mêmes accès sur tous les appareils", "The same data and the same access on any device"),
    ("Várias empresas na mesma conta, com troca no alto da tela", "Plusieurs entreprises dans le même compte, à choisir en haut de l'écran", "Several companies in the same account, switched at the top of the screen"),
    ("Recuperação de senha por e-mail", "Récupération du mot de passe par e-mail", "Password recovery by email"),
    ("Painel do NoteFlux em um celular", "Tableau de bord NoteFlux sur un mobile", "NoteFlux dashboard on a phone"),
    ("Nossa evolução não para nunca!", "Notre évolution ne s'arrête jamais !", "We never stop evolving!"),
    ("Nas próximas versões teremos:", "Dans les prochaines versions :", "Coming in the next versions:"),
    ("Conciliação com extratos bancários", "Rapprochement avec les relevés bancaires", "Bank statement reconciliation"),
    ("Comparar os lançamentos com o que entrou e saiu da conta.", "Comparer les écritures avec les entrées et sorties du compte.", "Compare entries with what went in and out of the account."),
    ("Demonstrativos de resultados", "Comptes de résultat", "Income statements"),
    ("Receitas, despesas e resultado organizados por período.", "Recettes, dépenses et résultat organisés par période.", "Income, expenses and result organised by period."),
    ("Projeções financeiras", "Projections financières", "Financial projections"),
    ("Uma visão dos próximos meses a partir do que já está previsto.", "Une vue des prochains mois à partir de ce qui est déjà prévu.", "A view of the coming months based on what is already planned."),
    ("E outras novidades a caminho.", "Et d'autres nouveautés en préparation.", "And more on the way."),
    ("Quer conhecer o NoteFlux?", "Envie de découvrir NoteFlux ?", "Want to know more about NoteFlux?"),
    ("Fale com o desenvolvedor pelo WhatsApp", "Contactez le développeur par WhatsApp", "Contact the developer on WhatsApp"),
    ("ou pelo e-mail", "ou par e-mail", "or by email"),
    ("Chamar no WhatsApp", "Écrire sur WhatsApp", "Message on WhatsApp"),
    ("As telas desta página usam nomes e valores fictícios.", "Les écrans de cette page utilisent des noms et des montants fictifs.", "The screens on this page use fictional names and amounts."),
]


IDIOMA_HTML = {"pt": "pt-BR", "fr": "fr", "en": "en"}


def _botao(rotulo, *bandeiras):
    """Botão fechado da lista de idiomas: só as bandeiras do idioma da página."""
    return f'<summary aria-label="{rotulo}">' + "".join(f'<img src="../bandeiras/{b}.svg" alt="" width="24" height="18">' for b in bandeiras) + "</summary>"


BOTAO = {"pt": _botao("Idioma: Português", "br", "pt"), "fr": _botao("Langue : Français", "fr"), "en": _botao("Language: English", "gb", "us")}


def gera(idioma, coluna):
    html = (SITE / "index.html").read_text(encoding="utf-8")
    # Primeiro os textos mais longos, para um trecho curto não estragar um maior.
    for linha in sorted(TEXTOS, key=lambda t: -len(t[0])):
        assert linha[0] in html, f"não está mais no index.html: {linha[0]}"
        novo = linha[coluna]
        if idioma == "fr":
            novo = re.sub(r" (?=[:?!](?: |$))", "\u00a0", novo).replace("'", "’") if "<" not in novo and "=" not in novo else novo
        html = html.replace(linha[0], novo)
    for antes, depois in [('lang="pt-BR">', f'lang="{IDIOMA_HTML[idioma]}">'), (' aria-current="true"', ""),
                          ('rel="canonical" href="https://www.noteflux.fr/pt/"', f'rel="canonical" href="https://www.noteflux.fr/{idioma}/"'),
                          ("https://systeme.noteflux.fr/idioma/pt", f"https://systeme.noteflux.fr/idioma/{idioma}"),
                          ('src="bandeiras/', 'src="../bandeiras/'), (BOTAO["pt"], BOTAO[idioma]),
                          *((f'href="{i}/"', f'href="../{i}/"') for i in IDIOMA_HTML)]:
        assert antes in html, antes
        html = html.replace(antes, depois)
    html = html.replace(f'href="../{idioma}/"', f'href="../{idioma}/" aria-current="true"')
    html = re.sub(r'src="telas/(\w+)-pt\.png"', rf'src="../telas/\1-{idioma}.png"', html)
    sobras = [] if idioma == "pt" else re.findall(r">[^<]*(?:ção|ções|ões|ã|õ|Lança|você)[^<]*<", html)
    assert not sobras, sobras
    destino = SITE / idioma / "index.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(html, encoding="utf-8", newline="\n")
    print(destino)


gera("pt", 0)
gera("fr", 1)
gera("en", 2)

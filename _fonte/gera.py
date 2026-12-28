"""Gera as páginas do site a partir de _fonte/index.html, em português.

/ e /fr/: francês, o idioma padrão. /br/: português. /pt/: a mesma página, para os links já divulgados. /en/: inglês.

Editar só _fonte/index.html e as traduções abaixo; depois rodar:  python _fonte/gera.py
O que fica entre <!-- só em português --> e <!-- fim --> não vai para o francês nem para o inglês.
Para com erro se algum texto daqui não existir mais na página ou se sobrar texto em português.
"""
import re
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent
TEXTOS = [  # português, francês, inglês
    ("NoteFlux: controle financeiro empresarial e pessoal", "NoteFlux : gestion financière professionnelle et personnelle", "NoteFlux: business and personal financial management"),
    ("Receitas, despesas e vencimentos da empresa ou da vida pessoal em um só lugar.", "Recettes, dépenses et échéances de l'entreprise ou de la vie personnelle au même endroit.", "Business or personal income, expenses and due dates in one place."),
    ('aria-label="Seções"', 'aria-label="Sections"', 'aria-label="Sections"'),
    (">Lançamentos<", ">Écritures<", ">Entries<"),
    (">Migrar / Exportar<", ">Migrer / Exporter<", ">Migrate / Export<"),
    (">Unidades e acessos<", ">Unités et accès<", ">Units and access<"),
    (">Celular<", ">Mobile<", ">Mobile<"),
    (">Ajuda<", ">Aide<", ">Help<"),
    (">Próximas versões<", ">Prochaines versions<", ">Coming next<"),
    (">Entrar<", ">Se connecter<", ">Sign in<"),
    ("Finanças claras e em dia", "Des finances claires et à jour", "Your finances, clear and up to date"),
    ("Cada nota no seu fluxo.", "Chaque note dans son flux.", "Every note in its flow."),
    ("aria-label=\"Como o NoteFlux trabalha\"", "aria-label=\"Comment fonctionne NoteFlux\"", "aria-label=\"How NoteFlux works\""),
    (">Traga<", ">Importez<", ">Bring<"),
    ("Seus dados antigos entram por planilha, conferidos antes de gravar.", "Vos anciennes données arrivent par tableur, vérifiées avant l'enregistrement.", "Your existing data comes in by spreadsheet, checked before saving."),
    (">Lance<", ">Saisissez<", ">Enter<"),
    ("Cada nota, boleto e recibo no lugar certo, com o anexo junto.", "Chaque facture et chaque reçu à sa place, avec la pièce jointe.", "Every invoice, bill and receipt in its place, with the file attached."),
    (">Confira<", ">Vérifiez<", ">Check<"),
    ("O que foi lançado é comparado com o extrato do banco.", "Ce qui a été saisi est comparé au relevé bancaire.", "What was entered is compared with the bank statement."),
    (">Envie<", ">Transmettez<", ">Send<"),
    ("O arquivo para o contador sai pronto para importar.", "Le fichier pour le comptable est prêt à importer.", "The file for your accountant is ready to import."),
    (">Planeje <", ">Planifiez <", ">Plan <"),
    ("Previsão orçamentária para decidir a hora de investir e a de cortar custos.", "Des prévisions budgétaires pour décider quand investir et quand réduire les coûts.", "Budget forecasts to help you decide when to invest and when to cut costs."),
    (">em breve<", ">bientôt<", ">coming soon<"),
    ("O NoteFlux reúne receitas, despesas e vencimentos, da empresa ou da vida pessoal. Ao entrar, você já vê o que está em atraso e o que vence nos próximos 15 dias.", "NoteFlux réunit les recettes, les dépenses et les échéances, de l'entreprise ou de la vie personnelle. Dès la connexion, vous voyez ce qui est en retard et ce qui arrive à échéance dans les 15 jours.", "NoteFlux brings together your income, expenses and due dates, for business or personal life. As soon as you sign in, you see what is overdue and what is due in the next 15 days."),
    ("Conhecer o sistema", "Découvrir le système", "Explore the system"),
    ("Painel do NoteFlux com receitas, despesas, resultado do mês, valores em atraso e gráficos dos últimos seis meses", "Tableau de bord NoteFlux avec recettes, dépenses, résultat du mois, montants en retard et graphiques des six derniers mois", "NoteFlux dashboard with income, expenses, result for the month, overdue amounts and charts for the last six months"),
    ("Encontre qualquer lançamento pelos filtros", "Retrouvez toute écriture grâce aux filtres", "Find any entry with the filters"),
    ("As listas são compactas como uma planilha: rosa para despesas, azul para receitas. O total do filtro aparece sempre no alto.", "Les listes sont compactes comme un tableur : rose pour les dépenses, bleu pour les recettes. Le total filtré s'affiche toujours en haut.", "Lists are as compact as a spreadsheet: pink for expenses, blue for income. The filtered total is always shown at the top."),
    ("Filtros por vencimento, valor, unidade, tipo, banco e pagamento", "Filtres par échéance, montant, unité, type, banque et paiement", "Filters by due date, amount, unit, type, bank and payment"),
    ("Do gráfico do painel direto para a lista já filtrada", "Du graphique du tableau de bord directement à la liste filtrée", "From a dashboard chart straight to the filtered list"),
    ("Clique no título da coluna para ordenar; clique de novo para inverter", "Cliquez sur le titre d'une colonne pour trier ; cliquez à nouveau pour inverser", "Click a column title to sort; click again to reverse"),
    ("Apresentação personalizada em Real, dólar ou euro, à escolha de cada empresa", "Affichage personnalisé en réal, dollar ou euro, au choix de chaque entreprise", "Personalised display in real, dollar or euro, chosen for each company"),
    ("(sem conversão direta entre moedas)", "(sans conversion directe entre devises)", "(no direct conversion between currencies)"),
    ("Despesas e receitas com os mesmos detalhes: status, emissão, parcelas e classificação", "Dépenses et recettes avec les mêmes détails : statut, émission, échelonnement et classification", "Expenses and income with the same details: status, issue date, instalments and classification"),
    ("Tipos de despesa e de receita definidos pela sua empresa", "Types de dépense et de recette définis par votre entreprise", "Expense and income types defined by your company"),
    ("Importação de despesas e de receitas por planilha, conferida antes de gravar", "Importation des dépenses et des recettes par tableur, vérifiée avant l'enregistrement", "Import of expenses and income by spreadsheet, checked before saving"),
    ("Banco de cada lançamento, com agência e conta cadastradas por empresa", "Banque de chaque écriture, avec agence et compte enregistrés par entreprise", "Bank for each entry, with branch and account registered per company"),
    ("Exportação para a contabilidade, com a conta contábil de fornecedores, clientes e bancos", "Export pour la comptabilité, avec le compte comptable des fournisseurs, clients et banques", "Export for bookkeeping, with the ledger account of suppliers, clients and banks"),
    ("Listagens em CSV, que abre no Excel, e em PDF pronto para imprimir, com a marca da sua empresa", "Listes en CSV, lisible dans Excel, et en PDF prêt à imprimer, au logo de votre entreprise", "Lists in CSV, which opens in Excel, and in print-ready PDF with your company logo"),
    ("Até 5 anexos por lançamento, como nota fiscal, boleto e comprovante", "Jusqu'à 5 pièces jointes par écriture : facture, avis de paiement, justificatif", "Up to 5 attachments per entry, such as invoices, payment slips and receipts"),
    ("Lista de despesas com filtros e linhas alternadas em rosa claro", "Liste des dépenses avec filtres et lignes alternées en rose clair", "Expense list with filters and alternating light pink rows"),
    ("Migre seus dados e encontre o que veio repetido", "Migrez vos données et repérez les doublons", "Migrate your data and find what came in twice"),
    ("Depois da importação dos dados, uma ferramenta própria ajuda você a identificar e corrigir as duplicidades. Ela mostra lado a lado os lançamentos com o mesmo fornecedor e o mesmo valor, quando os documentos ou as datas também coincidem.", "Après l'importation des données, un outil dédié vous aide à identifier et à corriger les doublons. Il affiche ensemble les écritures du même fournisseur et du même montant, quand les documents ou les dates coïncident aussi.", "After your data is imported, a dedicated tool helps you identify and correct duplicates. It shows side by side the entries with the same supplier and amount, when the documents or dates also match."),
    ("Na digitação do dia a dia, o sistema também confere: se o título parecer repetido, ele avisa antes de gravar. Quem decide é você, e confirmar uma duplicidade exige senha e justificativa.", "Lors de la saisie quotidienne, le système vérifie aussi : si une facture semble déjà saisie, il vous alerte avant l'enregistrement. C'est vous qui décidez, et confirmer un doublon exige un mot de passe et une justification.", "The system also checks as you type each day: if a bill looks repeated, it warns you before saving. You decide, and confirming a duplicate requires a password and a reason."),
    ("Tela com dois lançamentos parecidos da mesma papelaria, para o usuário classificar", "Écran avec deux écritures similaires de la même papeterie, à classer par l'utilisateur", "Screen with two similar entries from the same stationery shop for the user to classify"),
    ("Como funciona a importação", "Comment fonctionne l'importation", "How the import works"),
    ("Quatro passos, e nada é gravado sem a sua confirmação", "Quatre étapes, et rien n'est enregistré sans votre confirmation", "Four steps, and nothing is saved without your confirmation"),
    ("Baixe a planilha modelo. Ela já traz os títulos certos e as listas de unidades, tipos e bancos da sua empresa.", "Téléchargez le modèle. Il contient déjà les bons titres et les listes d'unités, de types et de banques de votre entreprise.", "Download the template. It already has the right headings and your company's lists of units, types and banks."),
    ("Cole os seus dados, um lançamento por linha. Despesas e receitas têm arquivos separados.", "Collez vos données, une écriture par ligne. Dépenses et recettes ont des fichiers séparés.", "Paste your data, one entry per row. Expenses and income have separate files."),
    ("Envie o arquivo. O sistema confere todas as linhas e mostra a linha, a coluna e o que corrigir.", "Envoyez le fichier. Le système vérifie toutes les lignes et indique la ligne, la colonne et la correction à faire.", "Send the file. The system checks every row and shows the row, the column and what to correct."),
    ("Com tudo certo, veja o total e confirme com a sua senha e um código recebido por e-mail.", "Si tout est correct, vérifiez le total et confirmez avec votre mot de passe et un code reçu par e-mail.", "When everything is right, check the total and confirm with your password and a code sent by email."),
    ("O que o arquivo precisa ter", "Ce que le fichier doit respecter", "What the file needs"),
    ("Formato Excel (.xlsx) ou CSV, sem senha e sem macros", "Format Excel (.xlsx) ou CSV, sans mot de passe ni macros", "Excel (.xlsx) or CSV format, with no password and no macros"),
    ("Dados na primeira aba, com os títulos da planilha modelo na primeira linha", "Données dans la première feuille, avec les titres du modèle sur la première ligne", "Data on the first sheet, with the template headings in the first row"),
    ("Nenhuma linha de total ou subtotal", "Aucune ligne de total ou de sous-total", "No total or subtotal rows"),
    ("Nenhum ponto e vírgula dentro dos campos", "Aucun point-virgule dans les champs", "No semicolons inside the fields"),
    ("Unidades, tipos e bancos já cadastrados no NoteFlux", "Unités, types et banques déjà enregistrés dans NoteFlux", "Units, types and banks already registered in NoteFlux"),
    ("Valores na moeda da empresa, porque o sistema não converte", "Montants dans la devise de l'entreprise, car le système ne convertit pas", "Amounts in the company's currency, because the system does not convert"),
    ("Como preencher cada coluna", "Comment remplir chaque colonne", "How to fill in each column"),
    ("<th>Coluna</th><th>Preenchimento</th><th>Regra</th>", "<th>Colonne</th><th>Saisie</th><th>Règle</th>", "<th>Column</th><th>Entry</th><th>Rule</th>"),
    ("<td>Obrigatório</td>", "<td>Obligatoire</td>", "<td>Required</td>"),
    ("<td>Opcional</td>", "<td>Facultatif</td>", "<td>Optional</td>"),
    ("<th>Unidade e tipo</th>", "<th>Unité et type</th>", "<th>Unit and type</th>"),
    ("Nomes iguais aos cadastrados", "Noms identiques à ceux enregistrés", "Same names as registered"),
    ("<th>Vencimento</th>", "<th>Échéance</th>", "<th>Due date</th>"),
    ("Dia/mês/ano, como 31/12/2026", "Jour/mois/année, comme 31/12/2026", "Day/month/year, such as 31/12/2026"),
    ("<th>Valor</th>", "<th>Montant</th>", "<th>Amount</th>"),
    ("Maior que zero, como 1.234,56, sem o símbolo da moeda", "Supérieur à zéro, comme 1.234,56, sans le symbole de la monnaie", "Greater than zero, such as 1.234,56, without the currency symbol"),
    ("<th>Fornecedor ou cliente</th>", "<th>Fournisseur ou client</th>", "<th>Supplier or client</th>"),
    ("Se não existir, é cadastrado junto", "S'il n'existe pas, il est ajouté en même temps", "If it does not exist, it is added at the same time"),
    ("<th>CNPJ ou CPF</th>", "<th>CNPJ ou CPF</th>", "<th>CNPJ or CPF</th>"),
    ("Precisa ser válido. Evita cadastro repetido", "Doit être valide. Évite les fiches en double", "Must be valid. Avoids repeated records"),
    ("<th>Banco e forma de pagamento</th>", "<th>Banque et mode de paiement</th>", "<th>Bank and payment method</th>"),
    ("Nomes das listas da planilha modelo", "Noms des listes du modèle", "Names from the lists in the template"),
    ("<th>Data de pagamento ou de recebimento</th>", "<th>Date de paiement ou de réception</th>", "<th>Payment date or date received</th>"),
    ("Não pode ser futura", "Ne peut pas être future", "Cannot be in the future"),
    ("<th>Status</th>", "<th>Statut</th>", "<th>Status</th>"),
    ("Se ficar vazio, vale a data: com data está quitado, sem data está em aberto", "S'il est vide, la date décide : avec date, réglé, sans date, ouvert", "If empty, the date decides: with a date it is settled, without one it is open"),
    ("<th>Emissão</th>", "<th>Émission</th>", "<th>Issue date</th>"),
    ("Não pode ser depois do vencimento", "Pas après l'échéance", "Cannot be after the due date"),
    ("<th>Parcela atual e total</th>", "<th>Échéance n° et nombre total</th>", "<th>Current and total instalments</th>"),
    ("As duas juntas, como 3 e 12", "Les deux ensemble, comme 3 et 12", "Both together, such as 3 and 12"),
    ("<th>Situação</th>", "<th>Situation</th>", "<th>Stage</th>"),
    ("Realizado ou projeção. Se ficar vazia, vale realizado", "Réalisé ou projection. Si elle est vide, réalisé", "Actual or projection. If empty, actual"),
    ("<th>Nº documento, classificação, descrição e observação</th>", "<th>N° de document, classification, description et remarque</th>", "<th>Document no., classification, description and note</th>"),
    ("Texto livre, com até 500 caracteres", "Texte libre, 500 caractères maximum", "Free text, up to 500 characters"),
    ("Suas proteções", "Vos protections", "Your safeguards"),
    ("Tudo ou nada: com um único erro, nenhuma linha entra, e não fica dado pela metade", "Tout ou rien : à la moindre erreur, aucune ligne n'est ajoutée et rien ne reste à moitié fait", "All or nothing: with a single error no row goes in, so nothing is left half done"),
    ("Lançamentos parecidos são apontados antes de gravar", "Les écritures similaires sont signalées avant l'enregistrement", "Similar entries are pointed out before saving"),
    ("Um arquivo já importado não entra duas vezes", "Un fichier déjà importé n'est pas accepté deux fois", "A file already imported is not accepted twice"),
    ("Dá para desfazer a importação inteira em até 7 dias", "L'importation entière peut être annulée dans les 7 jours", "The whole import can be undone within 7 days"),
    ("Só o administrador da empresa importa, e o histórico guarda quem fez e quando", "Seul l'administrateur de l'entreprise importe, et l'historique conserve qui l'a fait et quand", "Only the company administrator can import, and the history keeps who did it and when"),
    ("Sua empresa em sintonia com o escritório contábil", "Votre entreprise en phase avec le cabinet comptable", "Your company in step with your accounting firm"),
    ("O NoteFlux exporta despesas pagas e receitas recebidas em arquivo próprio para o sistema contábil. O escritório importa o arquivo, e ninguém precisa digitar tudo de novo.", "NoteFlux exporte les dépenses payées et les recettes encaissées dans un fichier adapté au logiciel comptable. Le cabinet importe le fichier, et personne n'a besoin de tout ressaisir.", "NoteFlux exports paid expenses and received income in a file made for the accounting system. The firm imports the file, and nobody has to type everything again."),
    ("Mais agilidade no fechamento do mês", "Une clôture mensuelle plus rapide", "A faster month-end close"),
    ("Menos retrabalho para a sua equipe e para o contador", "Moins de ressaisie pour votre équipe et pour le comptable", "Less rework for your team and your accountant"),
    ("Formatos para Questor, Alterdata, Contabit e Domínio, além de planilha padrão", "Formats pour Questor, Alterdata, Contabit et Domínio, ainsi qu'un tableau standard", "Formats for Questor, Alterdata, Contabit and Domínio, plus a standard spreadsheet"),
    ("O sistema aponta o que falta preencher antes de gerar o arquivo", "Le système signale ce qu'il reste à compléter avant de générer le fichier", "The system points out what is missing before creating the file"),
    ("Tela de exportação contábil com os lançamentos prontos e as contas de débito e crédito", "Écran d'export comptable avec les écritures prêtes et les comptes de débit et de crédit", "Accounting export screen with entries ready and their debit and credit accounts"),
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
    ("Também para as contas de casa", "Aussi pour les comptes de la maison", "For your household accounts too"),
    ("No uso pessoal, o NoteFlux fala a língua do dia a dia: grupos como casa, família e carro, quem recebe e quem paga. Já começa com tipos como mercado, moradia, saúde e lazer, e sem os campos da contabilidade.", "En usage personnel, NoteFlux parle le langage du quotidien : des groupes comme maison, famille et voiture, des bénéficiaires et des payeurs. Il commence avec des types comme courses, logement, santé et loisirs, sans les champs de comptabilité.", "For personal use, NoteFlux speaks everyday language: groups such as home, family and car, payees and payers. It starts with types such as groceries, housing, health and leisure, without the bookkeeping fields."),
    ("Nada some sem deixar registro", "Rien ne disparaît sans laisser de trace", "Nothing disappears without a record"),
    ("Histórico de alterações", "Historique des modifications", "Change history"),
    ("O sistema guarda quem incluiu, alterou ou excluiu, quando foi e quais eram os valores.", "Le système conserve qui a ajouté, modifié ou supprimé, quand, et quelles étaient les valeurs.", "The system keeps who added, changed or deleted something, when, and what the values were."),
    ("Exclusão sem perda", "Suppression sans perte", "Deletion without loss"),
    ("O lançamento excluído sai das telas, mas continua protegido nos nossos backups.", "L'écriture supprimée disparaît des écrans mais reste protégée dans nos sauvegardes.", "A deleted entry leaves the screens but stays protected in our backups."),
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
    ("Ampliação do botão Ajuda, que fica no alto da tela, à direita", "Agrandissement du bouton Aide, situé en haut à droite de l'écran", "Close-up of the Help button, at the top right of the screen"),
    ("Menu que abre em um clique, com até cinco links preferidos no alto da tela", "Menu qui s'ouvre en un clic, avec jusqu'à cinq liens préférés en haut de l'écran", "A menu that opens in one click, with up to five favourite links at the top of the screen"),
    ("Telas em português, francês e inglês", "Écrans en portugais, français et anglais", "Screens in Portuguese, French and English"),
    ("Os mesmos dados e os mesmos acessos em qualquer aparelho", "Les mêmes données et les mêmes accès sur tous les appareils", "The same data and the same access on any device"),
    ("Várias empresas na mesma conta, com troca no alto da tela", "Plusieurs entreprises dans le même compte, à choisir en haut de l'écran", "Several companies in the same account, switched at the top of the screen"),
    ("Recuperação de senha por e-mail", "Récupération du mot de passe par e-mail", "Password recovery by email"),
    ("Painel do NoteFlux em um celular", "Tableau de bord NoteFlux sur un mobile", "NoteFlux dashboard on a phone"),
    ("Nossa evolução não para nunca!", "Notre évolution ne s'arrête jamais !", "We never stop evolving!"),
    ("Nas próximas versões teremos:", "Dans les prochaines versions :", "Coming in the next versions:"),
    ("Contratos que lançam as próprias parcelas", "Des contrats qui créent leurs propres échéances", "Contracts that create their own instalments"),
    ("Cadastre o contrato uma vez, a receber ou a pagar. Um prazo de 36 meses vira 36 lançamentos futuros, cada um na sua data de vencimento.", "Enregistrez le contrat une seule fois, à recevoir ou à payer. Une durée de 36 mois devient 36 écritures futures, chacune à sa date d'échéance.", "Enter the contract once, receivable or payable. A 36-month term becomes 36 future entries, each on its due date."),
    ("Serviços com valor padrão, vários no mesmo contrato", "Services avec montant standard, plusieurs par contrat", "Services with standard amounts, several per contract"),
    ("Desconto em todas as parcelas ou só em uma, antes de gerar", "Remise sur toutes les échéances ou sur une seule, avant de les créer", "Discount on every instalment or just one, before creating them"),
    ("Reajuste por percentual nas parcelas em aberto, com histórico", "Révision en pourcentage des échéances ouvertes, avec historique", "Percentage adjustment on open instalments, with history"),
    ("Prazo indeterminado: a próxima parcela é criada sozinha", "Durée indéterminée : l'échéance suivante se crée toute seule", "Open-ended term: the next instalment is created automatically"),
    ("O seu modelo em Word preenchido com os dados do cliente", "Votre modèle Word rempli avec les données du client", "Your Word template filled in with the client's details"),
    ("Contrato assinado, aditivos e outros documentos guardados juntos", "Contrat signé, avenants et autres documents conservés ensemble", "Signed contract, amendments and other documents kept together"),
    ("Tela de um contrato com as parcelas, os descontos e o reajuste", "Écran d'un contrat avec les échéances, les remises et la révision", "Contract screen with the instalments, discounts and adjustment"),
    ("O extrato do banco conferido em poucos cliques", "Le relevé bancaire vérifié en quelques clics", "Your bank statement checked in a few clicks"),
    ("Envie o extrato em OFX ou PDF, como ele sai do site do banco. O NoteFlux encontra a despesa ou a receita de cada movimento e espera a sua confirmação.", "Envoyez le relevé en OFX ou PDF, tel que la banque le fournit. NoteFlux trouve la dépense ou la recette de chaque mouvement et attend votre confirmation.", "Send the statement in OFX or PDF, just as your bank provides it. NoteFlux finds the expense or income for each transaction and waits for your confirmation."),
    ("Sugestões por valor, data e banco", "Suggestions selon le montant, la date et la banque", "Suggestions by amount, date and bank"),
    ("Um crédito do banco pode reunir várias receitas", "Un crédit bancaire peut regrouper plusieurs recettes", "One bank credit can cover several income entries"),
    ("Tarifas e outros valores lançados com um botão: você só diz se é receita ou despesa", "Frais et autres montants saisis avec un bouton : vous indiquez seulement s'il s'agit d'une recette ou d'une dépense", "Fees and other amounts entered with one button: you just say whether it is income or an expense"),
    ("O arquivo enviado fica guardado, com cópia de segurança", "Le fichier envoyé est conservé, avec une sauvegarde", "The file you send is kept, with a backup"),
    ("Enviar o mesmo período de novo não duplica nada", "Renvoyer la même période ne crée aucun doublon", "Sending the same period again duplicates nothing"),
    ("Tudo pode ser desfeito", "Tout peut être annulé", "Everything can be undone"),
    ("Tela de conciliação com os movimentos do extrato e os lançamentos sugeridos", "Écran de rapprochement avec les mouvements du relevé et les écritures suggérées", "Reconciliation screen with the statement transactions and the suggested entries"),
    ("Demonstrativos de resultados", "Comptes de résultat", "Income statements"),
    ("Receitas, despesas e resultado organizados por período.", "Recettes, dépenses et résultat organisés par période.", "Income, expenses and result organised by period."),
    ("Projeções financeiras", "Projections financières", "Financial projections"),
    ("Uma visão dos próximos meses olhando o passado com o planejamento da empresa.", "Une vue des prochains mois qui croise le passé et la planification de l'entreprise.", "A view of the coming months that combines past results with the company's planning."),
    ("E outras novidades a caminho.", "Et d'autres nouveautés en préparation.", "And more on the way."),
    ("Versão do sistema: ", "Version du système : ", "System version: "),
    ("Quer conhecer o NoteFlux?", "Envie de découvrir NoteFlux ?", "Want to know more about NoteFlux?"),
    ("Toda boa parceria começa com uma conversa. Conte um pouco sobre a sua empresa e o que você gostaria de simplificar no dia a dia do financeiro.", "Toute belle collaboration commence par une conversation. Parlez-nous un peu de votre entreprise et de ce que vous aimeriez simplifier dans votre gestion financière au quotidien.", "Every good partnership starts with a conversation. Tell us a little about your company and what you would like to simplify in your day-to-day finances."),
    ("Deixe seu nome, seu WhatsApp e uma mensagem. Quem lê é o próprio desenvolvedor do sistema, e a resposta vai direto para o seu celular.", "Laissez votre nom, votre numéro WhatsApp et un message. C'est le développeur du système lui-même qui vous lit, et la réponse arrive directement sur votre mobile.", "Leave your name, your WhatsApp number and a message. The developer of the system reads it personally, and the reply goes straight to your phone."),
    ("Prefere escrever um e-mail?", "Vous préférez écrire un e-mail ?", "Prefer to write an email?"),
    (">Nome completo<", ">Nom complet<", ">Full name<"),
    (">WhatsApp / celular<", ">WhatsApp / mobile<", ">WhatsApp / mobile<"),
    ('placeholder="+55 55 99999-9999"', 'placeholder="+33 6 12 34 56 78"', 'placeholder="+44 7700 900123"'),
    ("Sua mensagem", "Votre message", "Your message"),
    ("Enviar mensagem", "Envoyer le message", "Send message"),
    ("Mensagem enviada. Obrigado pelo contato! A resposta chega pelo seu celular.", "Message envoyé. Merci de nous avoir écrit ! La réponse arrivera sur votre mobile.", "Message sent. Thank you for getting in touch! The reply will come to your phone."),
    ("Confira o número: informe o DDD e, se for de fora do Brasil, o código do país.", "Vérifiez le numéro : indiquez-le en entier, avec l'indicatif du pays.", "Check the number: enter it in full, with the country code."),
    ("Não use ponto e vírgula. Troque por vírgula e envie novamente.", "N'utilisez pas de point-virgule. Remplacez-le par une virgule et renvoyez le message.", "Do not use semicolons. Replace them with commas and send again."),
    ("Confira os campos: todos precisam ser preenchidos.", "Vérifiez les champs : ils doivent tous être remplis.", "Check the fields: all of them must be filled in."),
    ("Recebemos muitas mensagens agora há pouco. Tente mais tarde ou escreva para o nosso e-mail.", "Nous venons de recevoir beaucoup de messages. Réessayez plus tard ou écrivez-nous par e-mail.", "We have just received a lot of messages. Try again later or write to us by email."),
    ("Não foi possível enviar agora. Seu texto continua aqui: tente de novo ou escreva para o nosso e-mail.", "L'envoi n'a pas abouti. Votre texte est toujours là : réessayez ou écrivez-nous par e-mail.", "The message could not be sent. Your text is still here: try again or write to us by email."),
    ("As telas desta página usam nomes e valores fictícios.", "Les écrans de cette page utilisent des noms et des montants fictifs.", "The screens on this page use fictional names and amounts."),
]


IDIOMA_HTML = {"pt": "pt-BR", "fr": "fr", "en": "en"}
PASTA = {"pt": "br", "fr": "fr", "en": "en"}  # endereço oficial de cada idioma


def _botao(rotulo, *bandeiras):
    """Botão fechado da lista de idiomas: só as bandeiras do idioma da página."""
    return f'<summary aria-label="{rotulo}">' + "".join(f'<img src="../bandeiras/{b}.svg" alt="" width="24" height="18">' for b in bandeiras) + "</summary>"


BOTAO = {"pt": _botao("Idioma: Português", "br", "pt"), "fr": _botao("Langue : Français", "fr"), "en": _botao("Language: English", "gb", "us")}


def gera(idioma, coluna, pasta):
    """pasta: onde a página fica no site. Vazia, a raiz."""
    volta = "../" if pasta else ""
    html = (SITE / "_fonte" / "index.html").read_text(encoding="utf-8")
    if idioma != "pt":  # novidades que valem só para o Brasil
        html = re.sub(r" *<!-- só em português -->.*?<!-- fim -->\n", "", html, flags=re.S)
    # Primeiro os textos mais longos, para um trecho curto não estragar um maior.
    for linha in sorted(TEXTOS, key=lambda t: -len(t[0])):
        assert linha[0] in html, f"não está mais no index.html: {linha[0]}"
        novo = linha[coluna]
        if idioma == "fr":
            novo = re.sub(r" (?=[:?!](?: |$))", "\u00a0", novo).replace("'", "’") if "<" not in novo and "=" not in novo else novo
        html = html.replace(linha[0], novo)
    for antes, depois in [('lang="pt-BR">', f'lang="{IDIOMA_HTML[idioma]}">'), (' aria-current="true"', ""),
                          ('rel="canonical" href="https://www.noteflux.fr/br/"', f'rel="canonical" href="https://www.noteflux.fr/{PASTA[idioma]}/"'),
                          ("https://systeme.noteflux.fr/idioma/pt", f"https://systeme.noteflux.fr/idioma/{idioma}"),
                          ('src="bandeiras/', 'src="../bandeiras/'), (BOTAO["pt"], BOTAO[idioma]),
                          *((f'href="{p}/"', f'href="../{p}/"') for p in PASTA.values())]:
        assert antes in html, antes
        html = html.replace(antes, depois)
    html = html.replace(f'href="../{PASTA[idioma]}/"', f'href="../{PASTA[idioma]}/" aria-current="true"')
    html = re.sub(r'src="telas/(\w+)-pt\.png"', rf'src="../telas/\1-{idioma}.png"', html)
    sobras = [] if idioma == "pt" else re.findall(r">[^<]*(?:ção|ções|ões|ã|õ|Lança|você)[^<]*<", html)
    assert not sobras, sobras
    html = html.replace('="../', f'="{volta}')
    destino = SITE / pasta / "index.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(html, encoding="utf-8", newline="\n")
    print(destino)


gera("fr", 1, "")
gera("fr", 1, "fr")
gera("pt", 0, "br")
gera("pt", 0, "pt")
gera("en", 2, "en")

"""Gera as páginas do site a partir de _fonte/index.html, em português.

/ e /fr/: francês, o idioma padrão. /br/: português. /pt/: a mesma página, para os links já divulgados. /en/: inglês.
www.noteflux.com.br mostra a página /br/ deste mesmo site, pelo Caddy do servidor. As bandeiras levam ao endereço de OFICIAL.

Editar só _fonte/index.html e as traduções abaixo; depois rodar:  python _fonte/gera.py
O que fica entre <!-- só em português --> e <!-- fim --> não vai para o francês nem para o inglês.
Para com erro se algum texto daqui não existir mais na página ou se sobrar texto em português.
"""
import json
import re
from html import unescape
from pathlib import Path
from urllib.parse import quote

SITE = Path(__file__).resolve().parent.parent
TEXTOS = [  # português, francês, inglês
    # Exemplo fictício da abertura: a planilha e a conferência.
    ("Os seus dados na planilha", "Vos données dans le tableur", "Your data in the spreadsheet"),
    ("No NoteFlux, antes de gravar", "Dans NoteFlux, avant d'enregistrer", "In NoteFlux, before saving"),
    ("<td>05/01/2027</td>", "<td>05/01/2027</td>", "<td>5 Jan 2027</td>"),
    ("<td>13/01/2027</td>", "<td>13/01/2027</td>", "<td>13 Jan 2027</td>"),
    ("<td>21/01/2027</td>", "<td>21/01/2027</td>", "<td>21 Jan 2027</td>"),
    (">Imobiliaria Exemplo<", ">Immobiliere Exemple<", ">example real estate<"),
    (">energia modelo<", ">energie modele<", ">model energy<"),
    (">Energia Modelo SA<", ">Energie Modele SA<", ">Model Energy Ltd<"),
    (">Telecom Ficticia<", ">Telecom Fictif<", ">Fictional Telecom<"),
    (">2419,14<", ">2419,14<", ">2419.14<"), (">759,50<", ">759,50<", ">759.50<"), (">290,31<", ">290,31<", ">290.31<"),
    (">Certo<", ">Correct<", ">Correct<"), (">Parecidos<", ">Similaires<", ">Similar<"),
    (">Imobiliária Exemplo<", ">Immobilière Exemple<", ">Example Real Estate<"),
    ("Energia Modelo, linhas 3 e 4. É a mesma conta?", "Énergie Modèle, lignes 3 et 4. Est-ce la même facture ?", "Model Energy, rows 3 and 4. Is it the same bill?"),
    (">Telecom Fictícia<", ">Télécom Fictif<", ">Fictional Telecom<"),
    ("R$ 2.419,14", "2 419,14 €", "$2,419.14"), ("R$ 759,50", "759,50 €", "$759.50"), ("R$ 290,31", "290,31 €", "$290.31"),
    ("Nada foi gravado ainda. Você confere e confirma.", "Rien n'est encore enregistré. Vous vérifiez et confirmez.", "Nothing has been saved yet. You check and confirm."),
    ("aria-label=\"Seções\"", "aria-label=\"Sections\"", "aria-label=\"Sections\""),
    (">Entrar<", ">Se connecter<", ">Sign in<"),
    ("Painel do NoteFlux com receitas, despesas, resultado do mês, valores em atraso e gráficos dos últimos seis meses", "Tableau de bord NoteFlux avec recettes, dépenses, résultat du mois, montants en retard et graphiques des six derniers mois", "NoteFlux dashboard with income, expenses, result for the month, overdue amounts and charts for the last six months"),
    ("Contas a pagar e a receber, fáceis de encontrar", "Factures à payer et à encaisser, faciles à retrouver", "Bills to pay and money to receive, easy to find"),
    ("As listas são compactas como uma planilha: rosa para despesas, azul para receitas. O total do filtro aparece sempre no alto.", "Les listes sont compactes comme un tableur : rose pour les dépenses, bleu pour les recettes. Le total filtré s'affiche toujours en haut.", "Lists are as compact as a spreadsheet: pink for expenses, blue for income. The filtered total is always shown at the top."),
    ("Filtros por vencimento, valor, unidade, tipo, banco e pagamento", "Filtres par échéance, montant, unité, type, banque et paiement", "Filters by due date, amount, unit, type, bank and payment"),
    ("Listagens em CSV, que abre no Excel, e em PDF pronto para imprimir, com a marca da sua empresa", "Listes en CSV, lisible dans Excel, et en PDF prêt à imprimer, au logo de votre entreprise", "Lists in CSV, which opens in Excel, and in print-ready PDF with your company logo"),
    ("Até 5 anexos por lançamento, como nota fiscal, boleto e comprovante", "Jusqu'à 5 pièces jointes par écriture : facture, avis de paiement, justificatif", "Up to 5 attachments per entry, such as invoices, payment slips and receipts"),
    ("Lista de despesas com filtros e linhas alternadas em rosa claro", "Liste des dépenses avec filtres et lignes alternées en rose clair", "Expense list with filters and alternating light pink rows"),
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
    ("<th>Unidade</th>", "<th>Unité</th>", "<th>Unit</th>"),
    ("<th>Tipo de receita/despesa</th>", "<th>Type de recette/dépense</th>", "<th>Income/expense type</th>"),
    ("Nomes iguais aos cadastrados no NoteFlux", "Noms identiques à ceux enregistrés dans NoteFlux", "Same names as registered in NoteFlux"),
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
    ("Exportação contábil pronta para o seu contador", "Export prêt pour votre cabinet comptable", "Accounting export ready for your accountant"),
    ("O NoteFlux exporta despesas pagas e receitas recebidas em arquivo próprio para o sistema contábil. O escritório importa o arquivo, e ninguém precisa digitar tudo de novo.", "NoteFlux exporte les dépenses payées et les recettes encaissées dans un fichier adapté au logiciel comptable. Le cabinet importe le fichier, et personne n'a besoin de tout ressaisir.", "NoteFlux exports paid expenses and received income in a file made for the accounting system. The firm imports the file, and nobody has to type everything again."),
    ("Formatos para Questor, Alterdata, Contabit e Domínio, além de planilha padrão", "Formats pour Questor, Alterdata, Contabit et Domínio, ainsi qu'un tableau standard", "Formats for Questor, Alterdata, Contabit and Domínio, plus a standard spreadsheet"),
    ("O sistema aponta o que falta preencher antes de gerar o arquivo", "Le système signale ce qu'il reste à compléter avant de générer le fichier", "The system points out what is missing before creating the file"),
    ("Tela de exportação contábil com os lançamentos prontos e as contas de débito e crédito", "Écran d'export comptable avec les écritures prêtes et les comptes de débit et de crédit", "Accounting export screen with entries ready and their debit and credit accounts"),
    ("Documentos enviados como em uma conversa", "Des documents envoyés comme dans une conversation", "Documents sent like a conversation"),
    ("Mande notas, boletos e comprovantes pelo computador, ou fotografe com o celular. O NoteFlux lê o documento e pergunta se pode lançar. Você responde sim, e o lançamento está feito.", "Envoyez factures, avis de paiement et justificatifs depuis l'ordinateur, ou photographiez-les avec le téléphone. NoteFlux lit le document et demande s'il peut l'enregistrer. Vous répondez oui, et l'écriture est faite.", "Send invoices, payment slips and receipts from your computer, or photograph them with your phone. NoteFlux reads the document and asks if it can record it. You answer yes, and the entry is done."),
    ("Nota, boleto e comprovante ficam no mesmo lançamento", "Facture, avis de paiement et justificatif restent dans la même écriture", "Invoice, payment slip and receipt stay in the same entry"),
    ("Na dúvida, o documento espera a conferência de uma pessoa", "En cas de doute, le document attend la vérification d'une personne", "When in doubt, the document waits for a person to review it"),
    ("Cada assunto tem um protocolo, que aceita até 50 documentos", "Chaque sujet a son numéro d'envoi, qui accepte jusqu'à 50 documents", "Each subject has its own number and accepts up to 50 documents"),
    ("Conversa do NoteFlux com uma conta de energia lida e a pergunta se pode registrar a despesa", "Conversation NoteFlux avec une facture d'électricité lue et la question pour enregistrer la dépense", "NoteFlux conversation with an electricity bill read and the question to record the expense"),
    ("Também para as contas de casa", "Aussi pour les comptes de la maison", "For your household accounts too"),
    ("Dados e anexos são copiados todos os dias em arquivo criptografado.", "Les données et les pièces jointes sont copiées chaque jour dans un fichier chiffré.", "Data and attachments are copied every day to an encrypted file."),
    ("No computador ou no celular, sem instalar nada", "Sur ordinateur ou sur mobile, sans rien installer", "On a computer or phone, with nothing to install"),
    ("Telas em português, francês e inglês", "Écrans en portugais, français et anglais", "Screens in Portuguese, French and English"),
    ("Várias empresas na mesma conta, com troca no alto da tela", "Plusieurs entreprises dans le même compte, à choisir en haut de l'écran", "Several companies in the same account, switched at the top of the screen"),
    ("Painel do NoteFlux em um celular", "Tableau de bord NoteFlux sur un mobile", "NoteFlux dashboard on a phone"),
    ("Contratos que lançam as próprias parcelas", "Des contrats qui créent leurs propres échéances", "Contracts that create their own instalments"),
    ("Cadastre o contrato uma vez, a receber ou a pagar. Um prazo de 36 meses vira 36 lançamentos futuros, cada um na sua data de vencimento.", "Enregistrez le contrat une seule fois, à recevoir ou à payer. Une durée de 36 mois devient 36 écritures futures, chacune à sa date d'échéance.", "Enter the contract once, receivable or payable. A 36-month term becomes 36 future entries, each on its due date."),
    ("Reajuste por percentual nas parcelas em aberto, com histórico", "Révision en pourcentage des échéances ouvertes, avec historique", "Percentage adjustment on open instalments, with history"),
    ("Prazo indeterminado: a próxima parcela é criada sozinha", "Durée indéterminée : l'échéance suivante se crée toute seule", "Open-ended term: the next instalment is created automatically"),
    ("O seu modelo em Word preenchido com os dados do cliente", "Votre modèle Word rempli avec les données du client", "Your Word template filled in with the client's details"),
    ("Tela de um contrato com as parcelas, os descontos e o reajuste", "Écran d'un contrat avec les échéances, les remises et la révision", "Contract screen with the instalments, discounts and adjustment"),
    ("Conciliação bancária com o extrato em OFX ou PDF", "Rapprochement bancaire avec le relevé OFX ou PDF", "Bank reconciliation from your OFX or PDF statement"),
    ("Envie o extrato em OFX ou PDF, como ele sai do site do banco. O NoteFlux encontra a despesa ou a receita de cada movimento e espera a sua confirmação.", "Envoyez le relevé en OFX ou PDF, tel que la banque le fournit. NoteFlux trouve la dépense ou la recette de chaque mouvement et attend votre confirmation.", "Send the statement in OFX or PDF, just as your bank provides it. NoteFlux finds the expense or income for each transaction and waits for your confirmation."),
    ("Sugestões por valor, data e banco", "Suggestions selon le montant, la date et la banque", "Suggestions by amount, date and bank"),
    ("Enviar o mesmo período de novo não duplica nada", "Renvoyer la même période ne crée aucun doublon", "Sending the same period again duplicates nothing"),
    ("Tudo pode ser desfeito", "Tout peut être annulé", "Everything can be undone"),
    ("Tela de conciliação com os movimentos do extrato e os lançamentos sugeridos", "Écran de rapprochement avec les mouvements du relevé et les écritures suggérées", "Reconciliation screen with the statement transactions and the suggested entries"),
    ("Versão do sistema: ", "Version du système : ", "System version: "),
    ("Prefere escrever um e-mail?", "Vous préférez écrire un e-mail ?", "Prefer to write an email?"),
    ("placeholder=\"+55 55 99999-9999\"", "placeholder=\"+33 6 12 34 56 78\"", "placeholder=\"+44 7700 900123\""),
    ("Sua mensagem", "Votre message", "Your message"),
    ("Confira o número: informe o DDD e, se for de fora do Brasil, o código do país.", "Vérifiez le numéro : indiquez-le en entier, avec l'indicatif du pays.", "Check the number: enter it in full, with the country code."),
    ("Não use ponto e vírgula. Troque por vírgula e envie novamente.", "N'utilisez pas de point-virgule. Remplacez-le par une virgule et renvoyez le message.", "Do not use semicolons. Replace them with commas and send again."),
    ("Recebemos muitas mensagens agora há pouco. Tente mais tarde ou escreva para o nosso e-mail.", "Nous venons de recevoir beaucoup de messages. Réessayez plus tard ou écrivez-nous par e-mail.", "We have just received a lot of messages. Try again later or write to us by email."),
    ("Não foi possível enviar agora. Seu texto continua aqui: tente de novo ou escreva para o nosso e-mail.", "L'envoi n'a pas abouti. Votre texte est toujours là : réessayez ou écrivez-nous par e-mail.", "The message could not be sent. Your text is still here: try again or write to us by email."),
    ("As telas desta página usam nomes e valores fictícios.", "Les écrans de cette page utilisent des noms et des montants fictifs.", "The screens on this page use fictional names and amounts."),
    ("NoteFlux: sistema financeiro para pequenas empresas", "NoteFlux : gestion financière pour petites entreprises", "NoteFlux: financial software for small businesses"),
    (">Migração<", ">Migration<", ">Migration<"),
    (">Recursos<", ">Fonctions<", ">Features<"),
    (">Preço<", ">Tarif<", ">Pricing<"),
    (">Dúvidas<", ">Questions<", ">Questions<"),
    (">Falar no WhatsApp<", ">Écrire sur WhatsApp<", ">Chat on WhatsApp<"),
    ("Troque de sistema financeiro sem digitar tudo de novo", "Changez de logiciel financier sans tout ressaisir", "Switch financial systems without retyping everything"),
    (">Falar sobre a minha migração<", ">Parler de ma migration<", ">Talk about my migration<"),
    (">Ver como funciona<", ">Voir comment ça marche<", ">See how it works<"),
    ("Saiba o que a sua empresa tem a pagar e a receber", "Sachez ce que votre entreprise doit payer et recevoir", "Know what your company has to pay and collect"),
    ("Ao entrar, você vê o que está atrasado e o que vence nos próximos 15 dias, sem montar planilha.", "Dès la connexion, vous voyez les retards et les échéances des 15 prochains jours, sans préparer de tableau.", "As soon as you sign in, you see what is overdue and what is due in the next 15 days, with no spreadsheet to build."),
    (">Quero organizar meu financeiro<", ">Organiser mes finances<", ">Organise my finances<"),
    (">Ver o que muda<", ">Voir ce qui change<", ">See what changes<"),
    ("O financeiro da sua empresa, com quem criou o sistema do seu lado", "Les finances de votre entreprise, avec le créateur du logiciel à vos côtés", "Your company finances, with the creator of the system by your side"),
    ("Lance, confira com o banco e envie ao contador. Ficou em dúvida? Quem responde no WhatsApp é o próprio criador.", "Saisissez, vérifiez avec la banque et transmettez au comptable. Un doute ? C'est le créateur lui-même qui répond sur WhatsApp.", "Enter, check against the bank and send to your accountant. Not sure? The creator personally replies on WhatsApp."),
    (">Enviar uma mensagem<", ">Envoyer un message<", ">Send a message<"),
    (">Conhecer quem criou<", ">Découvrir le créateur<", ">Meet the creator<"),
    ("Ficou com dúvida? Você fala com o suporte e em até 3 dias úteis migrou!", "Un doute ? Vous parlez à l'assistance et, en 3 jours ouvrés maximum, la migration est faite !", "Any questions? You talk to support and in up to 3 working days you have migrated!"),
    ("Você fala direto com o criador. Resposta em até 24 horas, de segunda a sexta.", "Vous échangez directement avec le créateur. Réponse sous 24 heures, du lundi au vendredi.", "You talk directly to the creator. Reply within 24 hours, Monday to Friday."),
    ("Ver mensagem", "Voir le message", "Show message"),
    ("Pausar a troca de mensagens", "Mettre en pause le défilement", "Pause the rotating messages"),
    ("O seu controle financeiro ajuda ou dá mais trabalho?", "Votre gestion financière vous aide ou vous complique la vie ?", "Do your financial tools help, or make more work?"),
    ("Você digita a mesma conta em mais de um lugar.", "Vous saisissez la même facture à plusieurs endroits.", "You type the same bill in more than one place."),
    ("Só descobre a conta vencida quando chega a cobrança.", "Vous découvrez le retard quand arrive la relance.", "You only find out a bill is overdue when the reminder arrives."),
    ("Não sabe se o que está lançado bate com o banco.", "Vous ne savez pas si vos écritures correspondent à la banque.", "You are not sure your records match the bank."),
    ("No fim do mês, o contador pede tudo de novo.", "À la fin du mois, le comptable redemande tout.", "At month end, the accountant asks for everything again."),
    ("Depende de terceiros para saber como está a empresa.", "Vous dépendez d'autres personnes pour savoir où en est l'entreprise.", "You depend on others to know how the company is doing."),
    ("Quer trocar, mas tem medo de perder o que já lançou.", "Vous voulez changer, mais vous craignez de perdre vos données.", "You want to switch but fear losing what you have already entered."),
    ("Reconheceu duas ou mais? Vale uma conversa.", "Vous en reconnaissez deux ou plus ? Parlons-en.", "Recognise two or more? It is worth a chat."),
    ("Migre sua planilha ou seu sistema em 3 passos", "Migrez votre tableur ou votre logiciel en 3 étapes", "Move your spreadsheet or system in 3 steps"),
    ("Se o seu sistema atual gera planilha em Excel ou CSV, os dados podem vir para o NoteFlux. A migração leva até 3 dias úteis, e o suporte online acompanha você, sem custo, até o último dado entrar.", "Si votre logiciel actuel exporte en Excel ou CSV, vos données peuvent passer dans NoteFlux. La migration prend jusqu'à 3 jours ouvrés, et l'assistance en ligne vous accompagne gratuitement jusqu'à la dernière donnée.", "If your current system exports to Excel or CSV, your data can move to NoteFlux. Migration takes up to 3 working days, and free online support stays with you until the last record is in."),
    (">Baixe a planilha modelo<", ">Téléchargez le modèle<", ">Download the template<"),
    ("Ela já vem com os títulos certos e as listas da sua empresa.", "Il contient déjà les bons titres et les listes de votre entreprise.", "It already has the right headings and your company lists."),
    (">Cole e envie os seus dados<", ">Collez et envoyez vos données<", ">Paste and send your data<"),
    ("O sistema confere todas as linhas e mostra o que corrigir. Com um único erro, nada é gravado.", "Le système vérifie toutes les lignes et indique quoi corriger. À la moindre erreur, rien n'est enregistré.", "The system checks every row and shows what to correct. With a single error, nothing is saved."),
    (">Confira e confirme<", ">Vérifiez et confirmez<", ">Check and confirm<"),
    ("Você vê o total antes de gravar, com os lançamentos parecidos apontados. Dá para desfazer em até 7 dias.", "Vous voyez le total avant l'enregistrement, avec les écritures similaires signalées. Annulation possible dans les 7 jours.", "You see the total before saving, with similar entries pointed out. You can undo it within 7 days."),
    ("Ver os detalhes da importação", "Voir les détails de l'importation", "See the import details"),
    ("O que muda no seu dia a dia", "Ce qui change au quotidien", "What changes day to day"),
    (">Menos conta esquecida<", ">Moins de factures oubliées<", ">Fewer forgotten bills<"),
    ("Atrasos e vencimentos dos próximos 15 dias aparecem assim que você entra.", "Les retards et les échéances des 15 prochains jours s'affichent dès la connexion.", "Overdue items and the next 15 days of due dates appear as soon as you sign in."),
    (">Menos digitação<", ">Moins de saisie<", ">Less typing<"),
    ("Cadastre o contrato uma vez, e as parcelas são lançadas nas datas certas.", "Enregistrez le contrat une fois, et les échéances sont créées aux bonnes dates.", "Enter the contract once, and the instalments are created on the right dates."),
    (">Banco conferido<", ">Banque vérifiée<", ">Bank checked<"),
    ("Envie o extrato, e o sistema sugere a despesa ou a receita de cada movimento.", "Envoyez le relevé, et le système propose la dépense ou la recette de chaque mouvement.", "Send the statement, and the system suggests the expense or income for each transaction."),
    (">Contador sem retrabalho<", ">Comptable sans ressaisie<", ">No rework for your accountant<"),
    ("O arquivo sai pronto para o sistema contábil, sem digitar tudo de novo. Os comprovantes e os extratos do mês vão no mesmo pacote.", "Le fichier est prêt pour le logiciel comptable, sans tout ressaisir. Les justificatifs et les relevés du mois sont dans le même dossier.", "The file is ready for the accounting system, with nothing to retype. The month's receipts and bank statements go in the same package."),
    (">Cada pessoa no seu lugar<", ">Chacun à sa place<", ">Everyone in their place<"),
    ("Você decide quem lança, quem só consulta e quais unidades cada um vê.", "Vous décidez qui saisit, qui consulte seulement et quelles unités chacun voit.", "You decide who enters data, who only views it and which units each person sees."),
    (">Ajuda de verdade<", ">Une aide réelle<", ">Real help<"),
    ("Suporte online sem custo, com ligação por WhatsApp quando for preciso.", "Assistance en ligne gratuite, avec appel WhatsApp si nécessaire.", "Free online support, with a WhatsApp call when needed."),
    ("Para quem cuida do próprio financeiro", "Pour ceux qui gèrent eux-mêmes leurs finances", "For people who run their own finances"),
    (">Quem quer trocar de sistema<", ">Vous voulez changer de logiciel<", ">You want to switch systems<"),
    ("Você já tem lançamentos em outro programa e quer levá-los sem recomeçar do zero.", "Vous avez déjà des écritures ailleurs et voulez les reprendre sans repartir de zéro.", "You already have entries elsewhere and want to bring them without starting from scratch."),
    (">Quem ainda usa planilha<", ">Vous utilisez encore un tableur<", ">You still use a spreadsheet<"),
    ("O negócio cresceu, e a planilha não avisa o que vence nem mostra quem mudou o quê.", "L'activité a grandi, et le tableur n'annonce pas les échéances ni qui a changé quoi.", "The business has grown, and the spreadsheet does not warn about due dates or show who changed what."),
    (">Quem tem mais de uma unidade<", ">Vous avez plusieurs unités<", ">You have more than one unit<"),
    ("Você quer ver cada loja, filial ou empresa separada, ou várias juntas, sem abrir vários arquivos.", "Vous voulez voir chaque magasin, agence ou société séparément, ou plusieurs ensemble, sans ouvrir plusieurs fichiers.", "You want to see each shop, branch or company on its own, or several together, without opening several files."),
    ("no uso pessoal, os nomes das telas são os do dia a dia, sem termos de contabilidade.", "en usage personnel, les écrans parlent le langage du quotidien, sans termes comptables.", "for personal use, the screens use everyday words, without accounting terms."),
    ("Do lançamento ao contador, no mesmo lugar", "De la saisie au comptable, au même endroit", "From entry to accountant, in one place"),
    ("O NoteFlux abre no navegador, com os mesmos dados em qualquer aparelho. O histórico guarda quem incluiu, alterou ou excluiu cada lançamento.", "NoteFlux s'ouvre dans le navigateur, avec les mêmes données sur tous les appareils. L'historique conserve qui a ajouté, modifié ou supprimé chaque écriture.", "NoteFlux opens in the browser, with the same data on any device. The history keeps who added, changed or deleted each entry."),
    ("Você fala com quem faz o sistema", "Vous parlez à celui qui fait le logiciel", "You talk to the person who builds the system"),
    ("Com mais de 30 anos de experiência atendendo departamentos jurídicos e contábeis, migrando dados de sistemas antigos e desenvolvendo softwares próprios e para terceiros, conheço de perto os desafios da rotina empresarial.", "Avec plus de 30 ans d'expérience auprès de services juridiques et comptables, à migrer les données d'anciens systèmes et à développer des logiciels, les miens et ceux de clients, je connais de près les défis du quotidien des entreprises.", "With more than 30 years of experience serving legal and accounting departments, migrating data from legacy systems and building software of my own and for others, I know the daily challenges of running a business first-hand."),
    ("Durante essa caminhada, percebi que muitas empresas não tinham acesso a um sistema fácil de operar que, ao mesmo tempo, desse conta do rigor legal, fiscal e burocrático. Sem opção, acabavam sem controle da própria gestão ou totalmente reféns de terceiros.", "Au fil de ce parcours, j'ai constaté que beaucoup d'entreprises n'avaient pas accès à un système facile à utiliser et capable, en même temps, de répondre aux exigences légales, fiscales et administratives. Faute de choix, elles perdaient le contrôle de leur propre gestion ou dépendaient entièrement de tiers.", "Along the way, I saw that many companies had no access to a system that was easy to use and, at the same time, able to meet strict legal, tax and administrative requirements. With no alternative, they ended up without control of their own management or entirely dependent on third parties."),
    ("Foi dessa necessidade real que nasceu o NoteFlux.", "C'est de ce besoin bien réel qu'est né NoteFlux.", "NoteFlux was born from that real need."),
    ("Retrato de Rogério dos Santos Ferreira, criador do NoteFlux", "Portrait de Rogério dos Santos Ferreira, créateur de NoteFlux", "Portrait of Rogério dos Santos Ferreira, creator of NoteFlux"),
    ("Criador do NoteFlux", "Créateur de NoteFlux", "Creator of NoteFlux"),
    ("empresas já usam o NoteFlux.", "entreprises utilisent déjà NoteFlux.", "companies already use NoteFlux."),
    (">Escrever para o criador<", ">Écrire au créateur<", ">Write to the creator<"),
    (">A partir de<", ">À partir de<", ">From<"),
    ("R$ 120 <small>por mês</small>", "20 € <small>par mois</small>", "US$25 <small>or £17 a month</small>"),
    ("A partir do terceiro usuário por unidade, o valor é combinado conforme o seu caso.", "À partir du troisième utilisateur par unité, le tarif est convenu selon votre situation.", "From the third user per unit, the price is agreed case by case."),
    ("Nos primeiros 30 dias, você pode desistir sem multa: só paga as mensalidades já vencidas. Depois, a saída antes do prazo tem multa de 25% das mensalidades que faltam para completar os 12 meses.", "Pendant les 30 premiers jours, vous pouvez renoncer sans pénalité : vous ne payez que les mensualités déjà échues. Ensuite, un départ anticipé entraîne une pénalité de 25 % des mensualités restantes jusqu'au terme des 12 mois.", "In the first 30 days you can cancel with no fee: you only pay the monthly payments already due. After that, leaving early has a fee of 25% of the monthly payments remaining in the 12 months."),
    ("Sem taxa de implantação", "Sans frais de mise en place", "No set-up fee"),
    ("Migração e treinamento com suporte online, sem custo", "Migration et formation avec assistance en ligne, sans frais", "Migration and training with online support, at no cost"),
    ("Contrato com fidelidade de 12 meses", "Contrat avec engagement de 12 mois", "Contract with a 12-month commitment"),
    (">Pedir meu orçamento<", ">Demander mon devis<", ">Get my quote<"),
    ("Perguntas frequentes", "Questions fréquentes", "Frequently asked questions"),
    ("Quanto tempo leva para trazer meus dados?", "Combien de temps faut-il pour reprendre mes données ?", "How long does it take to bring in my data?"),
    ("Até 3 dias úteis. O suporte online acompanha você, sem custo, até a migração de todos os dados terminar.", "Jusqu'à 3 jours ouvrés. L'assistance en ligne vous accompagne, sans frais, jusqu'à la fin de la migration de toutes les données.", "Up to 3 working days. Online support stays with you, at no cost, until all your data has been migrated."),
    ("De quais sistemas posso migrar?", "Depuis quels logiciels puis-je migrer ?", "Which systems can I migrate from?"),
    ("De qualquer sistema que gere os dados em planilha Excel ou CSV. Os requisitos do arquivo estão na seção Migração, em \"Ver os detalhes da importação\".", "De tout logiciel capable d'exporter les données en Excel ou CSV. Les exigences du fichier se trouvent dans la section Migration, sous « Voir les détails de l'importation ».", "Any system that can export its data to Excel or CSV. The file requirements are in the Migration section, under \"See the import details\"."),
    ("E se algo der errado na importação?", "Et si l'importation se passe mal ?", "What if something goes wrong with the import?"),
    ("Com um único erro, nenhuma linha entra. Depois de importar, dá para desfazer tudo em até 7 dias.", "À la moindre erreur, aucune ligne n'est ajoutée. Après l'importation, tout peut être annulé dans les 7 jours.", "With a single error, no row goes in. After importing, you can undo everything within 7 days."),
    ("Preciso de treinamento?", "Ai-je besoin d'une formation ?", "Do I need training?"),
    ("O sistema é simples de usar e tem um manual com o passo a passo de cada tela. O treinamento é feito pelo suporte online, com ligação por WhatsApp, sem custo.", "Le système est simple à utiliser et comprend un manuel pas à pas pour chaque écran. La formation se fait avec l'assistance en ligne, par appel WhatsApp, sans frais.", "The system is simple to use and has a step-by-step manual for each screen. Training is given by online support, over a WhatsApp call, at no cost."),
    ("Meus dados ficam seguros?", "Mes données sont-elles en sécurité ?", "Is my data safe?"),
    ("Dados e anexos são copiados todos os dias em arquivo criptografado. Em aparelho novo, a entrada pede a senha e um código enviado por e-mail. Com um celular do Brasil cadastrado, trocar a senha ou o e-mail também pede um código por SMS. O histórico guarda cada inclusão, alteração e exclusão, e você define o que cada pessoa vê.", "Les données et les pièces jointes sont copiées chaque jour dans un fichier chiffré. Sur un nouvel appareil, la connexion demande le mot de passe et un code envoyé par e-mail. Avec un mobile du Brésil enregistré, changer le mot de passe ou l'e-mail demande aussi un code par SMS. L'historique conserve chaque ajout, modification et suppression, et vous définissez ce que chacun voit.", "Data and attachments are copied every day to an encrypted file. On a new device, signing in asks for the password and a code sent by email. With a Brazilian mobile registered, changing the password or email also asks for an SMS code. The history keeps every addition, change and deletion, and you set what each person sees."),
    ("Funciona para MEI e pessoa física?", "Est-ce adapté aux micro-entrepreneurs et aux particuliers ?", "Does it work for sole traders and individuals?"),
    ("Sim, para controlar receitas, despesas, contratos e vencimentos, com 50% de desconto nos primeiros três meses, válido no Brasil. O NoteFlux ainda não emite nota fiscal nem boleto.", "Oui, pour suivre les recettes, les dépenses, les contrats et les échéances. NoteFlux n'émet pas encore de factures.", "Yes, to keep track of income, expenses, contracts and due dates. NoteFlux does not issue invoices yet."),
    ("Se você sair, leva todos os seus dados, sem custo", "Si vous partez, vous emportez toutes vos données, sans frais", "If you leave, you take all your data with you, at no cost"),
    ("Uma planilha do Excel e todos os arquivos que você enviou.", "Un classeur Excel et tous les fichiers que vous avez envoyés.", "An Excel workbook and every file you uploaded."),
    ("Se eu sair, levo os meus dados?", "Si je pars, puis-je emporter mes données ?", "If I leave, can I take my data?"),
    ("Sim, sem custo. Você recebe uma planilha do Excel com os cadastros, os lançamentos, os contratos e o histórico, e todos os arquivos que enviou. As senhas não são incluídas. Outro formato ou outra organização dos dados tem orçamento à parte.", "Oui, sans frais. Vous recevez un classeur Excel avec les fiches, les écritures, les contrats et l'historique, ainsi que tous les fichiers que vous avez envoyés. Les mots de passe ne sont pas inclus. Un autre format ou une autre organisation des données fait l'objet d'un devis séparé.", "Yes, at no cost. You receive an Excel workbook with your records, entries, contracts and history, plus every file you uploaded. Passwords are not included. Another format or data layout is quoted separately."),
    ("Existe fidelidade?", "Y a-t-il un engagement ?", "Is there a minimum term?"),
    ("Sim, de 12 meses. Não há taxa de implantação.", "Oui, de 12 mois. Il n'y a pas de frais de mise en place.", "Yes, 12 months. There is no set-up fee."),
    (">Nome <", ">Nom <", ">Name <"),
    ("O que você usa hoje?", "Qu'utilisez-vous aujourd'hui ?", "What do you use today?"),
    (">(opcional)<", ">(facultatif)<", ">(optional)<"),
    ("Outro sistema, planilha, caderno...", "Autre logiciel, tableur, cahier...", "Another system, spreadsheet, notebook..."),
    ("Confira os campos: nome e WhatsApp precisam ser preenchidos.", "Vérifiez les champs : le nom et le numéro WhatsApp sont obligatoires.", "Check the fields: name and WhatsApp are required."),
    ("Conte o que você usa hoje e o que quer melhorar", "Dites-nous ce que vous utilisez et ce que vous voulez améliorer", "Tell us what you use today and what you want to improve"),
    ("Atendimento de segunda a sexta, exceto feriados, das 9h às 12h e das 13h30 às 17h30 (horário de Brasília).", "Assistance du lundi au vendredi, sauf jours fériés, de 9 h à 12 h et de 13 h 30 à 17 h 30 (heure de Brasília).", "Support Monday to Friday, except public holidays, 9:00 to 12:00 and 13:30 to 17:30 (Brasília time)."),
    ("Sistema financeiro para pequenas empresas, com migração de planilhas em até 3 dias úteis, conciliação bancária e arquivo para o contador.", "Logiciel financier pour petites entreprises : migration de vos tableurs en 3 jours ouvrés maximum, rapprochement bancaire et export comptable.", "Finance system for small businesses, with spreadsheet migration in up to 3 working days, bank reconciliation and accountant export."),
    ("Traga suas planilhas. O NoteFlux confere cada linha e avisa você sobre lançamentos parecidos antes de gravar.", "Apportez vos tableurs. NoteFlux vérifie chaque ligne et vous signale les écritures similaires avant d'enregistrer.", "Bring your spreadsheets. NoteFlux checks every line and warns you about similar entries before saving."),
    ("Sem taxa de implantação e com a migração incluída", "Sans frais de mise en place, migration comprise", "No set-up fee, and migration is included"),
    (">Quero receber resposta no WhatsApp<", ">Recevoir une réponse sur WhatsApp<", ">Get a reply on WhatsApp<"),
    ("Recebemos seu contato. Respondemos pelo WhatsApp em até 24 horas, de segunda a sexta.", "Nous avons bien reçu votre message. Nous répondons sur WhatsApp sous 24 heures, du lundi au vendredi.", "We have received your message. We reply on WhatsApp within 24 hours, Monday to Friday."),
    ("Quem lê é o próprio criador, e a resposta chega no seu WhatsApp em até 24 horas, de segunda a sexta.", "C'est le créateur lui-même qui vous lit, et la réponse arrive sur votre WhatsApp sous 24 heures, du lundi au vendredi.", "The creator reads it personally, and the reply reaches your WhatsApp within 24 hours, Monday to Friday."),
    ("Migração sem custo. Você pode desfazer a importação em até 7 dias.", "Migration sans frais. Vous pouvez annuler l'importation pendant 7 jours.", "Free migration. You can undo the import for up to 7 days."),
    ("Quais funções estão em preparação?", "Quelles fonctions sont en préparation ?", "Which features are being prepared?"),
    ("demonstrativos de resultados e projeções financeiras. Ainda não têm data de lançamento.", "Comptes de résultat et projections financières. Aucune date de sortie n'est encore fixée.", "Income statements and financial projections. No release date has been set yet."),
    (">(obrigatório)<", ">(obligatoire)<", ">(required)<"),
    ("Usamos seu nome, seu WhatsApp e sua mensagem para responder ao seu contato.", "Nous utilisons votre nom, votre numéro WhatsApp et votre message pour répondre à votre demande.", "We use your name, WhatsApp number and message to reply to you."),
]


IDIOMA_HTML = {"pt": "pt-BR", "fr": "fr", "en": "en"}
WHATSAPP = "https://wa.me/5555981570014"
MENSAGEM = {"pt": "Olá! Vi o NoteFlux e quero conversar sobre o financeiro da minha empresa. Hoje eu uso: ",
            "fr": "Bonjour ! J'ai vu NoteFlux et je souhaite parler des finances de mon entreprise. Aujourd'hui, j'utilise : ",
            "en": "Hello! I saw NoteFlux and would like to talk about my company finances. Today I use: "}
MIGRAR = {"pt": "Olá! Quero migrar para o NoteFlux.\nRamo da empresa: \nHoje eu uso (sistema ou planilha): ",
          "fr": "Bonjour ! Je souhaite passer à NoteFlux.\nActivité de l'entreprise : \nAujourd'hui, j'utilise (logiciel ou tableur) : ",
          "en": "Hello! I want to move to NoteFlux.\nLine of business: \nToday I use (system or spreadsheet): "}
PRECO = {"pt": [("120", "BRL")], "fr": [("20", "EUR")], "en": [("25", "USD"), ("17", "GBP")]}  # iguais aos da seção de preço
# Endereço oficial de cada idioma. Para dar um domínio próprio ao inglês, trocar aqui e no _fonte/index.html.
OFICIAL = {"pt": "https://www.noteflux.com.br/", "fr": "https://www.noteflux.fr/fr/", "en": "https://www.noteflux.fr/en/"}
LOCAL = {"pt": "pt_BR", "fr": "fr_FR", "en": "en_US"}  # og:locale


def _botao(rotulo, *bandeiras):
    """Botão fechado da lista de idiomas: só as bandeiras do idioma da página."""
    return f'<summary aria-label="{rotulo}">' + "".join(f'<img src="../bandeiras/{b}.svg" alt="" width="24" height="18">' for b in bandeiras) + "</summary>"


BOTAO = {"pt": _botao("Idioma: Português", "br", "pt"), "fr": _botao("Langue : Français", "fr"), "en": _botao("Language: English", "gb", "us")}


def _dados(html, idioma):
    """Dados estruturados para os buscadores, tirados da própria página. Sem avaliações: só entram quando forem reais."""
    def texto(trecho):
        return " ".join(unescape(re.sub(r"<!--.*?-->|<[^>]+>", "", trecho, flags=re.S)).split())
    perguntas = re.findall(r"<summary>(.*?)</summary><p>(.*?)</p>", html[html.index('id="duvidas"'):], flags=re.S)
    assert perguntas
    empresa = "https://www.noteflux.fr/#empresa"  # a mesma nos três idiomas. CNPJ e endereço entram quando o dono confirmar
    grafo = [
        {"@type": "Organization", "@id": empresa, "name": "NoteFlux", "url": "https://www.noteflux.fr/", "logo": "https://www.noteflux.fr/noteflux.fr.png",
         "email": "noteflux.fr@noteflux.fr", "contactPoint": {"@type": "ContactPoint", "contactType": "sales", "telephone": "+" + WHATSAPP.rsplit("/", 1)[1],
                                                              "availableLanguage": list(IDIOMA_HTML.values())}},
        {"@type": "SoftwareApplication", "name": "NoteFlux", "applicationCategory": "BusinessApplication", "operatingSystem": "Web",
         "inLanguage": IDIOMA_HTML[idioma], "image": re.search(r'og:image" content="([^"]+)"', html)[1], "publisher": {"@id": empresa},
         "url": OFICIAL[idioma], "description": unescape(re.search(r'name="description" content="([^"]+)"', html)[1]),
         "offers": [{"@type": "AggregateOffer", "lowPrice": valor, "priceCurrency": moeda} for valor, moeda in PRECO[idioma]]},
        {"@type": "FAQPage", "inLanguage": IDIOMA_HTML[idioma], "mainEntity": [{"@type": "Question", "name": texto(p), "acceptedAnswer": {"@type": "Answer", "text": texto(r)}} for p, r in perguntas]},
    ]
    return '<script type="application/ld+json">' + json.dumps({"@context": "https://schema.org", "@graph": grafo}, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"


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
                          (f'rel="canonical" href="{OFICIAL["pt"]}"', f'rel="canonical" href="{OFICIAL[idioma]}"'),
                          (f'og:url" content="{OFICIAL["pt"]}"', f'og:url" content="{OFICIAL[idioma]}"'),
                          ("https://www.noteflux.com.br/telas/painel-pt.png", f"{OFICIAL[idioma].split('/', 3)[0]}//{OFICIAL[idioma].split('/', 3)[2]}/telas/painel-{idioma}.png"),
                          ('og:locale" content="pt_BR"', f'og:locale" content="{LOCAL[idioma]}"'),
                          (f'href="{WHATSAPP}?migrar"', f'href="{WHATSAPP}?text={quote(MIGRAR[idioma])}"'),
                          (f'href="{WHATSAPP}"', f'href="{WHATSAPP}?text={quote(MENSAGEM[idioma])}"'),
                          ("https://systeme.noteflux.fr/idioma/pt", f"https://systeme.noteflux.fr/idioma/{idioma}"),
                          ('src="bandeiras/', 'src="../bandeiras/'), ('src="telas/criador.jpg"', 'src="../telas/criador.jpg"'), (BOTAO["pt"], BOTAO[idioma])]:
        assert antes in html, antes
        html = html.replace(antes, depois)
    html = html.replace(f'<a href="{OFICIAL[idioma]}"', f'<a href="{OFICIAL[idioma]}" aria-current="true"')
    html = re.sub(r'src="telas/(\w+)-pt\.png"', rf'src="../telas/\1-{idioma}.png"', html)
    sobras = [] if idioma == "pt" else re.findall(r">[^<]*(?:ção|ções|ões|ã|õ|Lança|você)[^<]*<", re.sub(r"<script>.*?</script>", "", html, flags=re.S))
    assert not sobras, sobras
    html = html.replace('="../', f'="{volta}')
    html = html.replace("<style>", _dados(html, idioma) + "<style>", 1)
    destino = SITE / pasta / "index.html"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(html, encoding="utf-8", newline="\n")
    print(destino)


gera("fr", 1, "")
gera("fr", 1, "fr")
gera("pt", 0, "br")
gera("pt", 0, "pt")
gera("en", 2, "en")

# Endereços para os buscadores, um mapa por domínio: só as páginas canônicas. A raiz do .fr e /pt/ são cópias de /fr/ e do .com.br.
# Os do .com.br ficam em /br/: o Caddy do servidor os entrega em www.noteflux.com.br/robots.txt e /sitemap.xml.
MAPAS = {"": ("https://www.noteflux.fr/", [OFICIAL["fr"], OFICIAL["en"]]),
         "br": ("https://www.noteflux.com.br/", [OFICIAL["pt"], "https://www.noteflux.com.br/boletos/"])}
for pasta, (dominio, paginas) in MAPAS.items():
    (SITE / pasta / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                              + "".join(f"  <url><loc>{p}</loc></url>\n" for p in paginas) + "</urlset>\n", encoding="utf-8", newline="\n")
    (SITE / pasta / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {dominio}sitemap.xml\n", encoding="utf-8", newline="\n")

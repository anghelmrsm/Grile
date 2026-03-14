"""
Management command to seed the database with sample data.
Usage: python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from grile.models import CustomUser, Subject, Topic, Question


SAMPLE_DATA = {
    'matematica': {
        'topics': ['Analiză Matematică', 'Algebră Liniară', 'Geometrie Analitică', 'Probabilități & Statistică'],
        'questions': [
            {
                'topic': 'Analiză Matematică',
                'content': r'Calculați $\lim_{x \to 0} \frac{\sin x}{x}$.',
                'options': [r'$0$', r'$1$', r'$\infty$', r'$\frac{1}{2}$'],
                'correct_answer': 'B',
                'explanation': r'Limita fundamentală trigonometrică: $\lim_{x \to 0} \frac{\sin x}{x} = 1$.',
                'difficulty': 'usor',
            },
            {
                'topic': 'Analiză Matematică',
                'content': r'Derivata funcției $f(x) = e^{2x} \cdot \sin x$ este:',
                'options': [
                    r'$e^{2x}(\cos x + 2\sin x)$',
                    r'$2e^{2x}\sin x$',
                    r'$e^{2x}\cos x$',
                    r'$e^{2x}(2\cos x - \sin x)$',
                ],
                'correct_answer': 'A',
                'explanation': r'Regula produsului: $(uv)^\prime = u^\prime v + uv^\prime$, cu $u=e^{2x}$, $v=\sin x$.',
                'difficulty': 'mediu',
            },
            {
                'topic': 'Algebră Liniară',
                'content': r'Determinantul matricei $A = \begin{pmatrix} 3 & 1 \\ 2 & 4 \end{pmatrix}$ este:',
                'options': ['10', '14', '12', '8'],
                'correct_answer': 'a',
                'explanation': r'$\det(A) = 3 \cdot 4 - 1 \cdot 2 = 10$.',
                'difficulty': 'usor',
            },
        ]
    },
    'informatica': {
        'topics': ['Algoritmi & Structuri de Date', 'Programare C/C++', 'Baze de Date', 'Rețele'],
        'questions': [
            {
                'topic': 'Algoritmi & Structuri de Date',
                'content': 'Complexitatea algoritmului de sortare QuickSort (cazul mediu) este:',
                'options': ['$O(n^2)$', '$O(n \\log n)$', '$O(n)$', '$O(\\log n)$'],
                'correct_answer': 'B',
                'explanation': 'QuickSort are complexitate medie $O(n \\log n)$, dar $O(n^2)$ în cel mai rău caz.',
                'difficulty': 'mediu',
            },
            {
                'topic': 'Programare C/C++',
                'content': 'Care este valoarea expresiei `5 & 3` în C++?',
                'options': ['8', '1', '7', '0'],
                'correct_answer': 'B',
                'explanation': '5 = 0101₂, 3 = 0011₂. AND bit cu bit: 0001₂ = 1.',
                'difficulty': 'mediu',
            },
            {
                'topic': 'Algoritmi & Structuri de Date',
                'content': 'Un arbore binar de căutare (BST) cu n noduri are înălțimea minimă:',
                'options': ['$n-1$', '$\\lfloor \\log_2 n \\rfloor$', '$n$', '$2n$'],
                'correct_answer': 'B',
                'explanation': 'Înălțimea minimă a unui BST echilibrat cu n noduri este $\\lfloor \\log_2 n \\rfloor$.',
                'difficulty': 'greu',
            },
        ]
    },
    'fizica': {
        'topics': ['Mecanică Clasică', 'Termodinamică', 'Electrostatică & Magnetism', 'Optică'],
        'questions': [
            {
                'topic': 'Mecanică Clasică',
                'content': r'Un corp de masă $m = 2\,\text{kg}$ se mișcă cu accelerația $a = 5\,\text{m/s}^2$. Forța rezultantă este:',
                'options': [r'$5\,\text{N}$', r'$10\,\text{N}$', r'$2.5\,\text{N}$', r'$7\,\text{N}$'],
                'correct_answer': 'B',
                'explanation': r'Legea a II-a a lui Newton: $F = ma = 2 \cdot 5 = 10\,\text{N}$.',
                'difficulty': 'usor',
            },
            {
                'topic': 'Termodinamică',
                'content': r'La transformarea izocorică a unui gaz ideal, lucrul mecanic efectuat este:',
                'options': [r'$L = nR\Delta T$', r'$L = 0$', r'$L = p\Delta V$', r'$L = Q$'],
                'correct_answer': 'B',
                'explanation': r'La transformarea izocorică volumul este constant ($\Delta V = 0$), deci $L = p \cdot \Delta V = 0$.',
                'difficulty': 'usor',
            },
            {
                'topic': 'Electrostatică & Magnetism',
                'content': r'Forța electrostatică dintre două sarcini $q_1 = q_2 = 1\,\mu\text{C}$ la distanța $r = 1\,\text{m}$ este (în vid):',
                'options': [r'$8.99 \times 10^{-3}\,\text{N}$', r'$8.99 \times 10^{-1}\,\text{N}$', r'$9 \times 10^{-6}\,\text{N}$', r'$8.99 \times 10^{0}\,\text{N}$'],
                'correct_answer': 'A',
                'explanation': r'Legea lui Coulomb: $F = k\frac{q_1 q_2}{r^2} = 9\times10^9 \cdot \frac{10^{-6} \cdot 10^{-6}}{1} = 9\times10^{-3}\,\text{N}$.',
                'difficulty': 'mediu',
            },
        ]
    }
}


class Command(BaseCommand):
    help = 'Populează baza de date cu date inițiale de exemplu'

    def handle(self, *args, **options):
        self.stdout.write('Seeding subiect...')

        for subject_key, data in SAMPLE_DATA.items():
            subject, _ = Subject.objects.get_or_create(name=subject_key)
            self.stdout.write(f'  Subiect: {subject.get_name_display()}')

            topics = {}
            for i, topic_name in enumerate(data['topics']):
                topic, _ = Topic.objects.get_or_create(subject=subject, name=topic_name, defaults={'order': i})
                topics[topic_name] = topic

            for q_data in data['questions']:
                topic = topics.get(q_data['topic'])
                if not Question.objects.filter(subject=subject, content=q_data['content']).exists():
                    Question.objects.create(
                        subject=subject,
                        topic=topic,
                        content=q_data['content'],
                        options=q_data['options'],
                        correct_answer=q_data['correct_answer'].upper(),
                        explanation=q_data.get('explanation', ''),
                        difficulty=q_data.get('difficulty', 'mediu'),
                    )
                    self.stdout.write(f'    + Întrebare adăugată: {q_data["content"][:50]}')

        # Create demo admin if not exists
        if not CustomUser.objects.filter(username='admin').exists():
            CustomUser.objects.create_superuser('admin', 'admin@grilemilitare.ro', 'admin1234')
            self.stdout.write(self.style.SUCCESS('Superuser creat: admin / admin1234'))

        self.stdout.write(self.style.SUCCESS('✔ Seed finalizat cu succes!'))

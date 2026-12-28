"""Populate Thoughtstellations with an example universe of interconnected ideas."""

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from ideas.models import Connection, Constellation, Idea, Reference


class Command(BaseCommand):
    help = "Seed a little universe of curiosity, care and interconnected thoughts."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username",
            default="demo",
            help="Owner of the sample universe (default: demo).",
        )

    @transaction.atomic
    def handle(self, *args, **options):
        owner, created = get_user_model().objects.get_or_create(
            username=options["username"]
        )
        if created:
            owner.set_unusable_password()
            owner.save(update_fields=["password"])

        # Constellations: one idea may belong to several worlds.
        constellations_data = {
            "interspecies": (
                "Więcej niż człowiek",
                "Relacje międzygatunkowe, sprawczość zwierząt i projektowanie "
                "technologii z myślą o istotach innych niż ludzie.",
            ),
            "poetry": (
                "Ciało, śmierć i czułość",
                "Poezja, ucieleśnione doświadczenie oraz interakcje, "
                "których nie da się sprowadzić do kliknięcia.",
            ),
            "city": (
                "Niewidzialne miasto",
                "Przestrzeń wspólna widziana oczami tych, "
                "których projektanci zbyt rzadko pytają o zdanie.",
            ),
            "ethics": (
                "Etyka i technologia",
                "Odpowiedzialne projektowanie, dostępność, sprawczość "
                "i pytanie o to, komu naprawdę służy rozwiązanie.",
            ),
            "thinking": (
                "Architektura myślenia",
                "Grafy, metafory, nieliniowość i odkrywanie związków "
                "między pozornie odległymi myślami.",
            ),
        }

        constellations = {}
        for key, (name, description) in constellations_data.items():
            constellations[key], _ = Constellation.objects.get_or_create(
                owner=owner,
                name=name,
                defaults={"description": description},
            )

        # A small library: real works plus explicitly fictional demo notes.
        T = Reference.ReferenceType
        references_data = {
            "mancini": (
                "Animal-Computer Interaction: A Manifesto",
                T.ARTICLE,
                "Clara Mancini — punkt wyjścia do myślenia o zwierzętach "
                "jako uczestnikach interakcji z technologią.",
            ),
            "singer": (
                "Animal Liberation",
                T.BOOK,
                "Peter Singer — inspiracja do rozważań o moralnym "
                "uwzględnianiu interesów innych gatunków.",
            ),
            "haraway": (
                "When Species Meet",
                T.BOOK,
                "Donna Haraway — relacje, współzależność i życie "
                "w świecie zamieszkanym przez wiele gatunków.",
            ),
            "hook": (
                "Designing with the Body: Somaesthetic Interaction Design",
                T.BOOK,
                "Kristina Höök — inspiracja do projektowania "
                "uwzględniającego cielesność doświadczenia.",
            ),
            "latour": (
                "Reassembling the Social",
                T.BOOK,
                "Bruno Latour — inspiracja do myślenia o sieciach "
                "ludzkich i nieludzkich aktorów.",
            ),
            "poetry": (
                "Halina Poświatowska — poezja",
                T.OTHER,
                "Motywy ciała, przemijania, miłości i natury "
                "jako punkt wyjścia do interaktywnego doświadczenia.",
            ),
            "suchman": (
                "Human-Machine Reconfigurations",
                T.BOOK,
                "Lucy Suchman — inspiracja do refleksji nad relacjami "
                "między ludźmi i technologią.",
            ),
            "fieldnotes": (
                "Notatki terenowe: Kamionek (demo)",
                T.OTHER,
                "Fikcyjna próbka notatek o potrzebach starszych mieszkańców, "
                "zieleni miejskiej i nie-ludzkich sąsiadach.",
            ),
            "dognotes": (
                "Codzienność człowieka i psa (demo)",
                T.OTHER,
                "Fikcyjny dziennik obserwacji sygnałów, rytuałów "
                "i komunikacji międzygatunkowej.",
            ),
            "graphnotes": (
                "Atlas metafor myślenia (demo)",
                T.OTHER,
                "Fikcyjny szkic o bańkach, konstelacjach, grafach "
                "i innych sposobach reprezentowania myśli.",
            ),
        }

        references = {}
        for key, (title, reference_type, description) in references_data.items():
            references[key], _ = Reference.objects.get_or_create(
                owner=owner,
                title=title,
                defaults={
                    "reference_type": reference_type,
                    "description": description,
                },
            )

        # Idea entries: title, description, status, constellations, references.
        S = Idea.Status
        ideas_data = {
            "dog_alert": (
                "Dog alert — technologia, która nie zastępuje więzi",
                "System alertów uruchamianych przez psy asystujące. "
                "Co się stanie, jeśli zaprojektujemy go dla pary człowiek–pies, "
                "a nie wyłącznie dla człowieka?",
                S.RED_GIANT,
                ["interspecies", "ethics"],
                ["mancini", "dognotes", "suchman"],
            ),
            "dog_no": (
                "Czy pies może powiedzieć nie?",
                "Interfejs powinien umożliwiać zwierzęciu nie tylko wykonanie "
                "zadania, ale też odmowę, przerwę i odejście. "
                "Jak zaprojektować możliwość wycofania zgody?",
                S.STAR,
                ["interspecies", "ethics"],
                ["mancini", "singer", "haraway"],
            ),
            "akuku": (
                "Akuku jako interfejs",
                "Czy spontaniczny rytuał człowieka i psa może być "
                "naturalną formą interakcji, bez ekranu, przycisku i instrukcji?",
                S.PROTOSTAR,
                ["interspecies", "poetry"],
                ["dognotes", "hook"],
            ),
            "animal_user": (
                "Użytkownicy bez konta użytkownika",
                "Zwierzę może uczestniczyć w interakcji, mimo że nie ma "
                "profilu, loginu ani reprezentacji w typowej personie UX. "
                "Czy nasze modele użytkownika są zbyt antropocentryczne?",
                S.STAR,
                ["interspecies", "ethics"],
                ["mancini", "latour", "suchman"],
            ),
            "cohabit": (
                "Czy wiewiórka jest interesariuszką?",
                "Rozszerzyć mapę interesariuszy projektu miejskiego "
                "o ptaki, wiewiórki, drzewa i relacje między nimi. "
                "Zastanowić się, jak reprezentować ich potrzeby.",
                S.PROTOSTAR,
                ["interspecies", "city"],
                ["haraway", "latour", "fieldnotes"],
            ),
            "women": (
                "Niewidzialne kobiety Kamionka",
                "Zaprojektować proces konsultacji, który pozwala starszym "
                "mieszkankom współdecydować o okolicy, również bez smartfona "
                "i bez konieczności publicznego zabierania głosu.",
                S.STAR,
                ["city", "ethics"],
                ["fieldnotes"],
            ),
            "living_map": (
                "Mapa miasta, które oddycha",
                "Alternatywna mapa dzielnicy: nie tylko budynki i drogi, "
                "lecz również cień drzew, siedliska, miejsca odpoczynku "
                "i codzienne trasy różnych mieszkańców.",
                S.PROTOSTAR,
                ["city", "interspecies", "thinking"],
                ["fieldnotes", "latour", "graphnotes"],
            ),
            "bench": (
                "Ławka jako infrastruktura troski",
                "Ławka nie jest tylko meblem miejskim. Może umożliwiać "
                "odpoczynek, spotkanie, obserwowanie innych gatunków "
                "i uczestniczenie w życiu wspólnoty.",
                S.NEBULA,
                ["city"],
                ["fieldnotes"],
            ),
            "poem": (
                "Poezja, którą można dotknąć",
                "Interaktywny kolaż inspirowany poezją Haliny Poświatowskiej: "
                "gałęzie, światło, oddech i fragmenty autorskiej warstwy tekstowej "
                "reagują na sposób eksplorowania obrazu.",
                S.RED_GIANT,
                ["poetry", "ethics"],
                ["poetry", "hook"],
            ),
            "body": (
                "Ciało jako interfejs",
                "Eksperymentować z interakcją poprzez tempo ruchu, pauzę "
                "i oddech. Nie każda interakcja musi opierać się na wyborze "
                "opcji albo wykonaniu mierzalnego zadania.",
                S.STAR,
                ["poetry", "ethics"],
                ["hook", "suchman"],
            ),
            "cherry": (
                "Wiśnia, która pamięta",
                "Cyfrowe drzewo, które zmienia się wraz z porą roku. "
                "Metafora przemijania i pamięci, bez punktów, nagród "
                "i konieczności osiągania celu.",
                S.NEBULA,
                ["poetry"],
                ["poetry", "hook"],
            ),
            "optimization": (
                "Nie wszystko musi zostać zoptymalizowane",
                "Kiedy automatyzacja wspiera autonomię, a kiedy odbiera "
                "przestrzeń na relacje, namysł i bycie razem? "
                "Być może sukces nie zawsze oznacza mniej czasu spędzonego "
                "na wykonywaniu jakiejś czynności.",
                S.STAR,
                ["ethics", "poetry"],
                ["suchman", "hook", "singer"],
            ),
            "ai_metrics": (
                "Co właściwie mierzy te 90%?",
                "Zaprojektować prezentację metryk AI, która pokazuje "
                "nie tylko wynik zagregowany, ale również błędy, "
                "niepewność, ograniczenia i konsekwencje dla użytkowników.",
                S.PROTOSTAR,
                ["ethics", "thinking"],
                ["suchman"],
            ),
            "curiosity": (
                "Curiosity over certainty",
                "Interfejs wspierający zadawanie pytań, zmianę zdania "
                "i eksplorację niepewności zamiast wymuszania "
                "jednej ostatecznej odpowiedzi.",
                S.STAR,
                ["ethics", "thinking"],
                ["graphnotes", "suchman"],
            ),
            "thoughtstellations": (
                "Thoughtstellations — gwiazdy muszą być!",
                "Osobisty wszechświat, w którym myśli mogą dryfować, "
                "przyciągać się i tworzyć konstelacje. "
                "Nie musimy polecieć w chmurę, ale gwiazdy muszą świecić.",
                S.RED_GIANT,
                ["thinking"],
                ["graphnotes", "latour"],
            ),
            "bubbles": (
                "Bańki, które się przenikają",
                "Konstelacje nie muszą przypominać rozłącznych kategorii. "
                "Może lepszą metaforą są dynamiczne bańki, "
                "które rosną, przecinają się i rozpadają?",
                S.PROTOSTAR,
                ["thinking"],
                ["graphnotes"],
            ),
            "gravity": (
                "Grawitacja skojarzeń",
                "Czy odległość, grubość linii i kierunkowość połączenia "
                "mogą pomóc w rozpoznawaniu charakteru relacji między myślami, "
                "bez narzucania ich hierarchii?",
                S.PROTOSTAR,
                ["thinking"],
                ["graphnotes", "latour"],
            ),
            "paper_atlas": (
                "Papierowy atlas myśli",
                "Odłożony eksperyment z kartkami i kolorowymi nićmi. "
                "Może kiedyś wróci jako analogowy prototyp cyfrowego grafu.",
                S.WHITE_DWARF,
                ["thinking"],
                ["graphnotes"],
            ),
            "silence": (
                "Czy ciszę można zaprojektować?",
                "",
                S.NEBULA,
                [],
                [],
            ),
        }

        ideas = {}
        for key, (title, description, status, groups, sources) in ideas_data.items():
            # Seeded ideas are public and available to every visitor.
            idea, _ = Idea.objects.get_or_create(
                owner=owner,
                title=title,
                defaults={"description": description, "status": status},
            )
            idea.constellations.add(*(constellations[group] for group in groups))
            idea.references.add(*(references[source] for source in sources))
            ideas[key] = idea

        # Connections: deliberately cross constellation boundaries.
        # ORBITING is directional; the other gravity types are symmetric.
        G = Connection.GravityType
        connections_data = [
            ("dog_alert", "dog_no", G.LOCKED,
             "System asystujący powinien szanować możliwość odmowy."),
            ("dog_alert", "animal_user", G.ORBITING,
             "Projekt alertu prowadzi do pytania o definicję użytkownika."),
            ("dog_alert", "akuku", G.TETHERED,
             "Codzienne rytuały mogą inspirować naturalne sposoby uruchamiania alertu."),
            ("dog_no", "optimization", G.LOCKED,
             "Większa efektywność nie uzasadnia odbierania sprawczości."),
            ("dog_no", "animal_user", G.FUSED,
             "Uznanie zwierzęcia za uczestnika interakcji wymaga uznania jego wyborów."),
            ("akuku", "body", G.TETHERED,
             "Obie idee wykorzystują cielesność zamiast obsługi ekranu."),
            ("animal_user", "cohabit", G.ORBITING,
             "Z pytania o użytkownika wynika pytanie o nieludzkich interesariuszy."),
            ("cohabit", "living_map", G.LOCKED,
             "Mapa powinna uwzględniać potrzeby różnych gatunków."),
            ("cohabit", "women", G.TETHERED,
             "Obie idee pytają o mieszkańców pomijanych w procesie projektowym."),
            ("women", "bench", G.ORBITING,
             "Potrzeby starszych osób inspirują refleksję o miejscach odpoczynku."),
            ("women", "living_map", G.TETHERED,
             "Mapa może uwidocznić codzienne trasy i bariery."),
            ("bench", "living_map", G.TETHERED,
             "Miejsca odpoczynku to część żywej infrastruktury miasta."),
            ("bench", "optimization", G.DRIFTING,
             "Może warto projektować także dla zatrzymania się, a nie tylko przepływu."),
            ("poem", "body", G.FUSED,
             "Ucieleśnione doświadczenie jest centralne dla interaktywnej poezji."),
            ("poem", "cherry", G.ORBITING,
             "Motyw przemijania inspiruje eksperyment z cyfrowym drzewem."),
            ("cherry", "living_map", G.DRIFTING,
             "Drzewo jako miejsce pamięci i nieludzki mieszkaniec miasta."),
            ("body", "optimization", G.TETHERED,
             "Interakcja może być doświadczeniem, a nie narzędziem wydajności."),
            ("body", "thoughtstellations", G.DRIFTING,
             "Jak nadać przestrzennej eksploracji grafu bardziej cielesny charakter?"),
            ("ai_metrics", "curiosity", G.LOCKED,
             "Wynik modelu nie powinien zamykać dyskusji o jego jakości."),
            ("ai_metrics", "optimization", G.TETHERED,
             "Metryka wydajności nie wyczerpuje wartości rozwiązania."),
            ("curiosity", "thoughtstellations", G.FUSED,
             "Otwartość na zmianę zdania jest fundamentem aplikacji."),
            ("thoughtstellations", "bubbles", G.ORBITING,
             "Nieliniowe myślenie inspiruje płynne konstelacje."),
            ("thoughtstellations", "gravity", G.LOCKED,
             "Znaczące relacje są centralnym elementem osobistego wszechświata."),
            ("bubbles", "gravity", G.TETHERED,
             "Obie metafory pomagają wizualizować dynamiczne związki."),
            ("paper_atlas", "thoughtstellations", G.ORBITING,
             "Analogowa eksploracja połączeń inspiruje graf cyfrowy."),
            ("paper_atlas", "gravity", G.DRIFTING,
             "Kolorowe nici mogą kiedyś stać się prototypem grawitacji skojarzeń."),
            ("living_map", "thoughtstellations", G.TETHERED,
             "Graf jako sposób reprezentowania złożonych relacji w przestrzeni."),
        ]

        for source, target, gravity, description in connections_data:
            source_idea = ideas[source]
            target_idea = ideas[target]

            # Avoid reversed duplicates of symmetric connections.
            if gravity != G.ORBITING:
                reverse = Connection.objects.filter(
                    source=target_idea,
                    target=source_idea,
                    created_by=owner,
                    gravity=gravity,
                )
                if reverse.exists():
                    continue

            Connection.objects.get_or_create(
                source=source_idea,
                target=target_idea,
                created_by=owner,
                gravity=gravity,
                defaults={"description": description},
            )

        self.stdout.write(self.style.SUCCESS(
            f"Universe seeded for '{owner.username}': "
            f"{len(constellations)} constellations, "
            f"{len(references)} references, "
            f"{len(ideas)} ideas, "
            f"{len(connections_data)} example connections."
        ))
        self.stdout.write("Curiosity over certainty. The stars must shine!")

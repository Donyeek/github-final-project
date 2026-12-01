"""Load a small course and mock exam for a local demonstration."""
from django.core.management.base import BaseCommand
from onlinecourse.models import Choice, Course, Lesson, Question


class Command(BaseCommand):
    help = "Create a sample course, lessons, and three-question exam."

    def handle(self, *args, **options):
        course, _ = Course.objects.get_or_create(
            name="Django Basics",
            defaults={"description": "A short introduction to Django and web applications."},
        )
        if not course.lessons.exists():
            Lesson.objects.create(course=course, title="Models and data", order=1,
                                  content="Django models describe the data stored by an application.")
            Lesson.objects.create(course=course, title="Views and templates", order=2,
                                  content="Views prepare information and templates display it.")
        if not course.questions.exists():
            seed = [
                ("What does an ORM help you work with?", ["Database records", "Image colors", "Browser tabs"], 0),
                ("Which file commonly maps app URLs?", ["models.py", "urls.py", "admin.py"], 1),
                ("What does a Django template render?", ["HTML pages", "SQL servers", "Python packages"], 0),
            ]
            for order, (text, answers, correct_index) in enumerate(seed, 1):
                question = Question.objects.create(course=course, text=text, order=order)
                for index, answer in enumerate(answers):
                    Choice.objects.create(question=question, text=answer, is_correct=index == correct_index)
        self.stdout.write(self.style.SUCCESS("Demo course and exam are ready."))

"""Course pages and mock exam submission/scoring."""
from django.db import transaction
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .models import Choice, Course, Enrollment, Question, Submission


def course_list(request):
    return render(request, "onlinecourse/course_list_bootstrap.html", {"course_list": Course.objects.all()})


def course_details(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    return render(request, "onlinecourse/course_details_bootstrap.html", {"course": course})


@require_POST
@transaction.atomic
def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    questions = list(course.questions.prefetch_related("choices"))
    if not questions:
        return HttpResponseBadRequest("This course does not have an exam yet.")

    enrollment = Enrollment.objects.create(
        user=request.user if request.user.is_authenticated else None,
        course=course,
    )
    submission = Submission.objects.create(enrollment=enrollment, total_questions=len(questions))
    score = 0
    selected_choices = []
    for question in questions:
        choice_id = request.POST.get(f"choice_{question.id}")
        if not choice_id:
            continue
        choice = Choice.objects.filter(pk=choice_id, question=question).first()
        if choice:
            selected_choices.append(choice)
            if choice.is_correct:
                score += 1
    submission.choices.set(selected_choices)
    submission.score = score
    submission.passed = score / len(questions) >= 0.7
    submission.save(update_fields=["score", "passed"])
    return redirect("onlinecourse:show_exam_result", course_id=course.id, submission_id=submission.id)


def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id, enrollment__course=course)
    selected_ids = set(submission.choices.values_list("id", flat=True))
    results = []
    for question in course.questions.prefetch_related("choices"):
        selected = next((choice for choice in question.choices.all() if choice.id in selected_ids), None)
        correct = next((choice for choice in question.choices.all() if choice.is_correct), None)
        results.append({"question": question, "selected": selected, "correct": correct,
                        "is_correct": bool(selected and selected.is_correct)})
    percentage = round(submission.score * 100 / submission.total_questions) if submission.total_questions else 0
    return render(request, "onlinecourse/exam_result_bootstrap.html", {
        "course": course, "submission": submission, "results": results, "percentage": percentage,
    })

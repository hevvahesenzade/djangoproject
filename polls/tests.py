import datetime
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse
from .models import Question, Choice

def create_question(question_text, days):
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time)

class QuestionModelTests(TestCase):
    def test_was_published_recently_with_future_question(self):
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)

class QuestionIndexViewTests(TestCase):
    def test_no_questions(self):
        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sorğular mövcud deyil.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_past_question(self):
        question = create_question("Keçmiş sual", days=-30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [question])

    def test_future_question(self):
        create_question("Gələcək sual", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "Sorğular mövcud deyil.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_future_and_past_question(self):
        past = create_question("Keçmiş sual", days=-30)
        create_question("Gələcək sual", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [past])

    def test_two_past_questions(self):
        q1 = create_question("Keçmiş sual 1", days=-30)
        q2 = create_question("Keçmiş sual 2", days=-5)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [q2, q1])

class QuestionVoteViewTests(TestCase):
    def test_vote_increments_choice_count(self):
        question = create_question("Sevdiyin rəng hansıdır?", days=-1)
        choice1 = question.choice_set.create(choice_text="Mavi", votes=0)
        choice2 = question.choice_set.create(choice_text="Sarı", votes=0)
        choice3 = question.choice_set.create(choice_text="Qara", votes=0)
        response = self.client.post(
            reverse('polls:vote', args=(question.id,)),
            {'choice': choice2.id}
        )
        self.assertEqual(response.status_code, 302)
        choice1.refresh_from_db()
        choice2.refresh_from_db()
        choice3.refresh_from_db()
        self.assertEqual(choice1.votes, 0)
        self.assertEqual(choice2.votes, 1)
        self.assertEqual(choice3.votes, 0)




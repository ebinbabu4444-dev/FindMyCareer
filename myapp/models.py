# from django.db import models

# class Question(models.Model):
#     text_en = models.CharField(max_length=255)
#     order = models.IntegerField(default=0)
#     class Meta: ordering = ['order']
#     def __str__(self): return f"{self.order}. {self.text_en}"

# class Option(models.Model):
#     question = models.ForeignKey(Question, related_name='options', on_delete=models.CASCADE)
#     text_en = models.CharField(max_length=255)
#     category = models.CharField(max_length=50)
#     def __str__(self): return f"{self.text_en} ({self.category})"

# class UserResult(models.Model):
#     name = models.CharField(max_length=100)
#     phone = models.CharField(max_length=20)
#     recommended_career = models.CharField(max_length=100)
#     created_at = models.DateTimeField(auto_now_add=True)

# # --- NEW MODEL FOR THE RESULT PAGE ---
# class CareerRoadmap(models.Model):
#     category_code = models.CharField(max_length=50, unique=True, help_text="e.g., cyber_security")
#     title = models.CharField(max_length=100, help_text="e.g., Cyber Security Specialist")
#     description = models.TextField(help_text="You seem naturally alert to safety...")
#     tag1 = models.CharField(max_length=50, blank=True)
#     tag2 = models.CharField(max_length=50, blank=True)
#     tag3 = models.CharField(max_length=50, blank=True)
#     skill1 = models.CharField(max_length=100)
#     skill2 = models.CharField(max_length=100)
#     skill3 = models.CharField(max_length=100)

#     def __str__(self):
#         return self.title

# from django.db import models

# class Question(models.Model):
#     text_en = models.CharField(max_length=255)
#     order = models.IntegerField(default=0)
#     class Meta: ordering = ['order']
#     def __str__(self): return f"{self.order}. {self.text_en}"

# class Option(models.Model):
#     question = models.ForeignKey(Question, related_name='options', on_delete=models.CASCADE)
#     text_en = models.CharField(max_length=255)
#     category = models.CharField(max_length=50)
#     def __str__(self): return f"{self.text_en} ({self.category})"

# class UserResult(models.Model):
#     name = models.CharField(max_length=100)
#     phone = models.CharField(max_length=20)
#     recommended_career = models.CharField(max_length=100)
#     created_at = models.DateTimeField(auto_now_add=True)

# class CareerRoadmap(models.Model):
#     category_code = models.CharField(max_length=50, unique=True, help_text="e.g., cyber_security")
#     title = models.CharField(max_length=100, help_text="e.g., Cyber Security Specialist")
#     description = models.TextField(help_text="You seem naturally alert to safety...")
    
#     # --- NEW FIELD ADDED HERE ---
#     image = models.ImageField(upload_to='career_images/', blank=True, null=True, help_text="Upload an image for this career")
    
#     tag1 = models.CharField(max_length=50, blank=True)
#     tag2 = models.CharField(max_length=50, blank=True)
#     tag3 = models.CharField(max_length=50, blank=True)
#     skill1 = models.CharField(max_length=100)
#     skill2 = models.CharField(max_length=100)
#     skill3 = models.CharField(max_length=100)

#     def __str__(self):
#         return self.title



# ============== 26-11

from django.db import models

class Question(models.Model):
    text_en = models.CharField(max_length=255)
    order   = models.IntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.order}. {self.text_en}"


class Option(models.Model):
    question = models.ForeignKey(
        Question, related_name='options', on_delete=models.CASCADE
    )
    text_en  = models.CharField(max_length=255)
    category = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.text_en} ({self.category})"


class UserResult(models.Model):
    name               = models.CharField(max_length=100)
    phone              = models.CharField(max_length=20)
    # NEW FIELD: To save the status from your new interface
    current_status     = models.CharField(max_length=50, blank=True, null=True) 
    recommended_career = models.CharField(max_length=100)
    created_at         = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} → {self.recommended_career}"


class CareerRoadmap(models.Model):
    category_code = models.CharField(
        max_length=50, unique=True, help_text="e.g., cyber_security"
    )
    title       = models.CharField(max_length=100, help_text="e.g., Cyber Security Specialist")
    description = models.TextField(help_text="You seem naturally alert to safety...")

    # --- Admin uploads the picture here ---
    image = models.ImageField(
        upload_to='career_images/',
        blank=True,
        null=True,
        help_text="Upload an image for this career",
    )

    tag1 = models.CharField(max_length=50, blank=True)
    tag2 = models.CharField(max_length=50, blank=True)
    tag3 = models.CharField(max_length=50, blank=True)
    skill1 = models.CharField(max_length=100)
    skill2 = models.CharField(max_length=100)
    skill3 = models.CharField(max_length=100)

    def __str__(self):
        return self.title
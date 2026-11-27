# from django.contrib import admin
# from .models import Question, Option, UserResult, CareerRoadmap

# @admin.register(CareerRoadmap)
# class CareerRoadmapAdmin(admin.ModelAdmin):
#     list_display = ('category_code', 'title')
#     # This organizes the admin form so it looks cleaner
#     fieldsets = (
#         ('Basic Info', {
#             'fields': ('category_code', 'title', 'description', 'image')
#         }),
#         ('Tags & Skills', {
#             'fields': ('tag1', 'tag2', 'tag3', 'skill1', 'skill2', 'skill3')
#         }),
#     )

# class OptionInline(admin.TabularInline):
#     model = Option
#     extra = 6
#     exclude = ['Question'] # <--- Fixed lowercase 'q'

# class QuestionAdmin(admin.ModelAdmin):
#     list_display = ('order', 'text_en')
#     ordering = ('order',)
#     inlines = [OptionInline]

# class UserResultAdmin(admin.ModelAdmin):
#     list_display = ('name', 'phone', 'recommended_career', 'created_at')
#     list_filter = ('recommended_career',)
#     search_fields = ('name', 'phone')

# admin.site.register(Question, QuestionAdmin)
# admin.site.register(Option)
# admin.site.register(UserResult, UserResultAdmin)




# ---------------- 26-11

from django.contrib import admin
from .models import Question, Option, UserResult, CareerRoadmap


@admin.register(CareerRoadmap)
class CareerRoadmapAdmin(admin.ModelAdmin):
    list_display  = ('category_code', 'title', 'image_status')
    search_fields = ('category_code', 'title')

    @admin.display(description='Image')
    def image_status(self, obj):
        return "✅ uploaded" if obj.image else "❌ missing"

    fieldsets = (
        ('Basic Info', {
            'fields': ('category_code', 'title', 'description', 'image')
        }),
        ('Tags & Skills', {
            'fields': ('tag1', 'tag2', 'tag3', 'skill1', 'skill2', 'skill3')
        }),
    )


class OptionInline(admin.TabularInline):
    model = Option
    extra = 6
    # 'question' FK is hidden automatically in an inline — do NOT exclude it.


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('order', 'text_en')
    ordering     = ('order',)
    inlines      = [OptionInline]


@admin.register(UserResult)
class UserResultAdmin(admin.ModelAdmin):
    list_display  = ('name', 'phone', 'recommended_career', 'created_at')
    list_filter   = ('recommended_career',)
    search_fields = ('name', 'phone')


# Keep standalone Option registration if you want to edit Options from the sidebar too.
# Remove this line if you prefer inline-only editing.
admin.site.register(Option)
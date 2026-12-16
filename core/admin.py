from django.contrib import admin


class BaseModelAdmin(admin.ModelAdmin):
    """Admin de base pour tout modèle héritant de BaseModel."""

    list_per_page = 50
    exclude = ('is_deleted', 'deleted_at')

    def get_queryset(self, request):
        return self.model.all_objects.get_queryset()

    def get_readonly_fields(self, request, obj=None):
        ro = list(super().get_readonly_fields(request, obj))
        if 'id' not in ro:
            ro.append('id')
        if 'created_at' not in ro and hasattr(self.model, 'created_at'):
            ro.append('created_at')
        if 'updated_at' not in ro and hasattr(self.model, 'updated_at'):
            ro.append('updated_at')
        return ro

    actions = ['soft_delete_selected', 'restore_selected']

    @admin.action(description='Supprimer (soft delete)')
    def soft_delete_selected(self, request, queryset):
        n = 0
        for obj in queryset:
            if hasattr(obj, 'is_deleted') and not obj.is_deleted:
                obj.delete()
                n += 1
        self.message_user(request, f"{n} objet(s) supprimé(s) (soft delete).")

    @admin.action(description='Restaurer')
    def restore_selected(self, request, queryset):
        n = 0
        for obj in queryset:
            if getattr(obj, 'is_deleted', False):
                obj.restore()
                n += 1
        self.message_user(request, f"{n} objet(s) restauré(s).")


from django.contrib import admin

from .models import Organization, Membership, Invitation

class InvitationAdmin(admin.ModelAdmin):
    list_display = ('email', 'organization', 'role', 'accepted', 'token')
    readonly_fields = ('token',)

admin.site.register(Organization)
admin.site.register(Membership)
admin.site.register(Invitation, InvitationAdmin)
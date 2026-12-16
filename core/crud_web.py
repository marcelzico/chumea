from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse, reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView


class BaseListView(LoginRequiredMixin, ListView):
    template_name = 'core/crud_liste.html'
    paginate_by = 50


class BaseCreateView(LoginRequiredMixin, CreateView):
    template_name = 'core/crud_form.html'

    def get_success_url(self):
        return reverse_lazy(self.liste_url_name)


class BaseUpdateView(LoginRequiredMixin, UpdateView):
    template_name = 'core/crud_form.html'

    def get_success_url(self):
        return reverse_lazy(self.liste_url_name)


class BaseDeleteView(LoginRequiredMixin, DeleteView):
    template_name = 'core/crud_confirm_delete.html'

    def get_success_url(self):
        return reverse_lazy(self.liste_url_name)

    def form_valid(self, form):
        success_url = self.get_success_url()
        self.object.delete()  # soft delete
        return super().form_valid(form)


def creer_urls_crud(app_prefix, registre, namespace=None):
    """
    namespace : si fourni (ex. 'utilisateur_web'), les noms d'URL
    passés au contexte sont préfixés par '<namespace>:'.
    """
    from django.urls import path
    urls = []

    for entree in registre:
        slug = entree['slug']
        modele = entree['modele']
        form = entree['form']
        titre = entree['titre']
        liste_name = f'{app_prefix}_{slug}_liste'
        create_name = f'{app_prefix}_{slug}_create'
        update_name = f'{app_prefix}_{slug}_update'
        delete_name = f'{app_prefix}_{slug}_delete'

        # Noms « bruts » pour path(name=...)
        # Noms « résolus » pour le contexte (avec namespace si fourni)
        def resolu(n):
            return f'{namespace}:{n}' if namespace else n

        ctx_commun = {
            'titre': titre,
            'url_liste': resolu(liste_name),
            'url_create': resolu(create_name),
            'url_update': resolu(update_name),
            'url_delete': resolu(delete_name),
        }

        liste_vue = type(
            f'{modele.__name__}ListView', (BaseListView,),
            {'model': modele, 'extra_context': ctx_commun},
        )
        create_vue = type(
            f'{modele.__name__}CreateView', (BaseCreateView,),
            {
                'model': modele, 'form_class': form,
                'liste_url_name': resolu(liste_name),
                'extra_context': {**ctx_commun, 'mode': 'create'},
            },
        )
        update_vue = type(
            f'{modele.__name__}UpdateView', (BaseUpdateView,),
            {
                'model': modele, 'form_class': form,
                'liste_url_name': resolu(liste_name),
                'extra_context': {**ctx_commun, 'mode': 'update'},
            },
        )
        delete_vue = type(
            f'{modele.__name__}DeleteView', (BaseDeleteView,),
            {
                'model': modele, 'liste_url_name': resolu(liste_name),
                'extra_context': ctx_commun,
            },
        )

        urls += [
            path(f'{slug}/', liste_vue.as_view(), name=liste_name),
            path(f'{slug}/nouveau/', create_vue.as_view(), name=create_name),
            path(f'{slug}/<uuid:pk>/editer/', update_vue.as_view(), name=update_name),
            path(f'{slug}/<uuid:pk>/supprimer/', delete_vue.as_view(), name=delete_name),
        ]

    return urls



---
layout: basic
lang: fr
translation_key: editing
title: Modifier ce site
description: Un guide pour les collègues qui rédigent et révisent le contenu.
section: home
nav_order: 2
top_nav: true
---

## Utiliser l’éditeur de contenu

[Ouvrir Decap CMS]({{ '/admin/' | relative_url }}). Connectez-vous avec GitHub après la configuration du fournisseur d’authentification Netlify. Choisissez un type de page et modifiez les versions EN et FR côte à côte. Complétez les deux versions avant d’enregistrer. Enregistrez un brouillon, demandez une révision et publiez après la réussite des contrôles. La publication fusionne le contenu dans `main`.

L’éditeur préserve les identifiants de langue et les liens entre traductions, et met à jour la date de modification. Les chapitres utilisent le mode Markdown pour préserver les ancres; les autres pages offrent aussi le texte enrichi. Utilisez **Site image / Image du site** pour insérer une image portable. La modification dans GitHub reste disponible ci-dessous.

## Modifier une page dans votre navigateur

1. Ouvrez la page à modifier et sélectionnez **Modifier cette page sur GitHub**, au bas de la page.
2. Connectez-vous à GitHub. Sélectionnez le crayon si l’éditeur n’est pas ouvert.
3. Modifiez le texte sous la deuxième ligne `---`. L’onglet **Preview** permet de vérifier la mise en forme Markdown; il ne montre pas la mise en page complète du site.
4. Mettez à jour `updated` au début du fichier, au format `AAAA-MM-JJ`.
5. Ouvrez le fichier anglais correspondant et apportez la même modification. Les deux pages ont la même valeur `translation_key`.
6. Sélectionnez **Commit changes**, puis **Create a new branch for this commit and start a pull request**. Décrivez la modification et ajoutez la version anglaise à la même branche.
7. Demandez à un collègue de réviser les deux langues. Vérifiez que le contrôle **Build and deploy** réussit avant la fusion. Les modifications fusionnées dans `main` sont publiées automatiquement une fois GitHub Pages configuré.

Une demande de tirage (*pull request*) est une proposition de modification que votre équipe peut réviser avant publication. Aucune installation de logiciel n’est nécessaire pour ces étapes.

## Trouver le bon fichier

| Contenu | Anglais | Français |
| --- | --- | --- |
| Compte | `content/en/guide/your-account.md` | `content/fr/guide/your-account.md` |
| Publication proactive | `content/en/guide/proactive-publication.md` | `content/fr/guide/proactive-publication.md` |
| Téléversement de données | `content/en/guide/upload-data.md` | `content/fr/guide/upload-data.md` |
| Exemple d’événement | `content/en/events/authoring-workshop.md` | `content/fr/events/authoring-workshop.md` |

Le lien **English / Français** mène à la version correspondante de la page.

## Ajouter une page

1. Dans le dépôt, ouvrez `templates/fr/` et choisissez `basic.md`, `section.md`, `documentation.md` ou `event.md`. Copiez son contenu.
2. Dans `content/fr/`, sélectionnez **Add file → Create new file**, choisissez un nom court comme `contact.md`, puis collez le modèle.
3. Remplacez le titre, la description et le texte. Attribuez une valeur unique à `translation_key`, par exemple `contact`.
4. Créez le fichier correspondant dans `content/en/` à partir du modèle anglais. Conservez le même `translation_key`; utilisez `lang: en` et du contenu anglais.
5. Proposez les deux fichiers dans la même demande de tirage. Chaque page publiée doit exister en anglais et en français.

### Choisir une mise en page

| Mise en page | Utilisation | Champs particuliers |
| --- | --- | --- |
| `basic` | Page de renseignements simple | Aucun |
| `section` | Page d’accueil d’une section avec cartes | `child_section` |
| `documentation` | Chapitre de guide avec menu latéral | `section`, `nav_order` |
| `event` | Activité avec date, lieu et programme | `starts_at`, `ends_at`, `timezone`, `location` |

Pour ajouter automatiquement une carte sur une page de section, donnez à `section` la valeur du `child_section` de cette page. Les pages ayant le même `section` partagent un menu latéral; `nav_order` détermine leur ordre. Utilisez les mêmes noms de section dans les deux langues. Pour ajouter un lien au menu principal, indiquez `top_nav: true` et un numéro `nav_order`. Les modèles ne sont pas publiés.

## Les renseignements au début du fichier

Le bloc entre les lignes `---` s’appelle l’en-tête YAML (*front matter*). Conservez les noms des champs en anglais dans les deux langues.

```yaml
---
layout: basic
lang: fr
translation_key: contact
title: "Nous joindre"
description: "Comment joindre l’équipe."
updated: "2026-12-02"
section: home
nav_order: 5
---
```

Utilisez des guillemets autour d’un titre ou d’une description contenant deux-points. Gardez `lang` à `en` ou `fr`. Ne traduisez pas `translation_key` ni `section`. Utilisez les dates ISO (`AAAA-MM-JJ`); les heures d’événement comprennent un décalage comme `2027-01-20T13:00:00-05:00`. Indiquez un fuseau IANA, par exemple `America/Toronto`.

Le menu latéral reprend automatiquement les listes **Sur cette page** et **Dans cette section** de votre Markdown, y compris les listes imbriquées. Mettez-les à jour lorsque vous ajoutez ou renommez une section; les liens doivent mener aux ancres correspondantes. Aucun menu distinct n’est à modifier.

## Les bases de Markdown

```markdown
## Titre de section

Un paragraphe avec du **texte en gras** et de l’*italique*.

- Un élément de liste
- Un autre élément

[Texte du lien](https://example.com)
```

Utilisez `##` pour les sections : la mise en page fournit déjà le titre principal. Choisissez des titres descriptifs et un texte de remplacement utile pour chaque image. Les guides importés comprennent des ancres HTML comme `<a id="registry-account"></a>`; conservez-les pour préserver les liens de section.

Pour les liens internes, ajoutez automatiquement le chemin du projet avec Liquid :

{% raw %}
```liquid
[Votre compte]({{ '/fr/guide/your-account/' | relative_url }})
![Décrivez l’image]({{ '/assets/images/exemple.png' | relative_url }})
```
{% endraw %}

Téléversez les images dans `assets/images/` avec **Add file → Upload files**. Évitez les espaces dans les noms de fichiers. Remplacez le chemin d’exemple par celui de votre image.

## Réviser avant de publier

- Lisez les deux versions et testez le changement de langue.
- Vérifiez les liens, les titres, les descriptions d’images et les dates.
- Confirmez la réussite du contrôle de la demande de tirage. Il génère le site et vérifie les liens internes, les images, les ancres et les paires linguistiques.
- L’aperçu Markdown de GitHub n’est pas un aperçu complet du site. Pour voir le site généré, demandez à un responsable d’utiliser les instructions locales du README. Les demandes de tirage sont validées, mais aucun aperçu public n’est déployé.

## Le contenu importé

Les trois chapitres du guide ont été importés le 2 décembre 2026 à partir des sources officielles anglaises et françaises. Les captures d’écran sont enregistrées dans le dépôt. Chaque chapitre renvoie à sa source. Ce contenu est un instantané : les modifications de ce site ne changent pas ouvert.canada.ca. Modifiez les pages comme des fichiers Markdown ordinaires. Le script d’importation facultatif exige une option explicite de remplacement pour protéger les modifications rédactionnelles.

# Lallier Finance

## Website

- [Bootstrap grid system
](https://getbootstrap.com/docs/5.1/layout/grid/)
- [jQuery
](https://jquery.com/) pour le formulaire de contact et l'effet de fondu sur le texte.

## Infra

- Le nom de domaine lallierfinance.com est enregistré chez AWS et managé par AWS Route 53.
- Le nom de domaine lallierfinance.fr est enregistré chez OVH et redirige vers le .com
- Le site est hébergé sur AWS S3 et AWS CloudFront.
- Le certificat SSL est généré par AWS Certificate Manager. (voir région us-east-1)
- La logique du serveur du formulaire de contact est écrite en Node.js et est hébergée sur AWS Lambda.
- Les emails sont envoyés avec AWS SES.

## Redirections

.com
- http://lallierfinance.com -> https://lallierfinance.com
- http://www.lallierfinance.com -> https://lallierfinance.com
- https://www.lallierfinance.com -> https://lallierfinance.com

.fr
- http://lallierfinance.fr -> https://lallierfinance.com
- http://www.lallierfinance.fr -> https://lallierfinance.com
- https://lallierfinance.fr -> https://lallierfinance.com
- https://www.lallierfinance.fr -> https://lallierfinance.com

## Sync S3

[AWS Command Line Interface](https://aws.amazon.com/cli/)

```shell
$ aws s3 sync website s3://lallierfinance.com
```

## CloudFront

Il faut invalider le cache de CloudFront après une mise à jour du site sur le bucket S3 pour que les changements soient immediatement visibles.

```shell
$ aws cloudfront create-invalidation --distribution-id E2A7CGDHKXDJVD --paths "/*"
```

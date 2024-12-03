# bubble-wrap
A small package to help publish python packages

The `bubble-wrap` package provides 3 CLI scripts that help determine when to publish a package
using `poetry`. The conditions required for publishing a new version of a package are:
1. The version number is a valid semantic version for a regular release
2. A package with the same version number is not already published
3. The version bump is a simple patch, minor, or major bump
  - (e.g. 1.0.0 -> 1.2.0 is invalid because there is no 1.1.0)

The three CLI scripts are:
- `safe-publish`: publish the package only if version is valid, version bump is single increment,
  and the given version is not already published
- `already-published`: check if version already exists
  (fails with exit code != 0 if version does _not_ exist)
- `check-version`: check if version is valid
  (fails with exit code != 0 otherwise)


## Using `bubble-wrap`
`bubble-wrap` is intended to be a development dependency in python projects that publish
packages to Artifactory using `poetry`. To use `bubble-wrap` add it to the project as
a dev dependency:
```bash
poetry add --dev bubble-wrap
```

Incorporate `bubble-wrap` into your CI/CD pipeline. For example, in CircleCI's `config.yml`:
```yaml
version: 2.1

parameters:
  image-tag:
    type: string
    default: 3.7.13

jobs:

  # ... (other jobs)

  publish_package:
  working_directory: ~/project/<package-name>
  docker:
    - image: cimg/python:<< pipeline.parameters.image-tag >>
  steps:
    - checkout
    - attach_workspace:
        at: ~/project/<package-name>
    - run:
        name: Configure shell to activate virtualenv
        command: echo "source /home/circleci/project/<package-name>/.venv/bin/activate" >> ${BASH_ENV}
    - run:
        name: Build and publish package
        command: |
          export ARTIFACTORY_USERNAME=${ARTIFACTORY_PYTHON_USER}
          export ARTIFACTORY_PASSWORD=${ARTIFACTORY_PYTHON_PASSWORD}

          if [ -n "${CIRCLE_TAG}" ]; then
            poetry version $(echo ${CIRCLE_TAG})
            allow_prerelease="--allow-prerelease"
          fi
          poetry build
          poetry config repositories.sonder-publish https://sonder.jfrog.io/artifactory/api/pypi/sonder-python/

          safe-publish \
            --package-name=<package-name> \
            --version=$(poetry version -s) \
            --repository=sonder-publish \
            --username=${ARTIFACTORY_USERNAME} \
            --password=${ARTIFACTORY_PASSWORD} \
            ${allow_prerelease}

workflows:
  version: 2
  build_test_push:
    jobs:
      # ... (other jobs)
      - publish_package:
          name: "Publish beta package"
          context:
            - dockerization
          requires:
            - validate_code
          filters:
            <<: *publish-beta-package-tag-filters
            branches:
              ignore: /.*/
      - publish_package:
          name: "Publish package"
          context:
            - dockerization
          requires:
            - validate_code
          filters:
            branches:
              only: main
```

For more details about publishing packages at Sonder, check out the
[Publishing Python Packages](https://sonder.help/en/Engineering/Data/HowToGuides/PublishingPythonPackagesWithCircleCI)
How-To article.

## Dependency Management
This project uses `Dependabot` to manage dependencies and keep them up-to-date. 
`Dependabot` is configured to check for updates daily and will first try to resolve dependencies
using the public `PyPI` registry then it will check the private `AWS CodeArtifact` registry.

To access the private registry, Dependabot authenticates using a token stored in the `CODE_ARTIFACT_TOKEN` GitHub secret.
This token is automatically refreshed, ensuring uninterrupted access to the private registry. [Here is the repo for dependabot-secret-updater](https://github.com/Flatbook/dependabot-secret-updater)

The `Dependabot` configuration is defined in the `.github/dependabot.yml` file. 

For more details about `Dependabot`, check the [official documentation](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/configuration-options-for-the-dependabot.yml-file#assignees).
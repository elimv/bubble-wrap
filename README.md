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

  publish_cli_package:
    working_directory: ~/project/project-repo
    docker:
      - image: cimg/python:<< pipeline.parameters.image-tag >>
    steps:
      - checkout
      - attach_workspace:
          at: ~/project/project-repo
      - run:
          name: Build and publish package
          command: |
            poetry build
            poetry config repositories.sonder-publish https://sonder.jfrog.io/artifactory/api/pypi/sonder-python/
            safe-publish --repository sonder-publish -u ${ARTIFACTORY_PYTHON_USER} -p ${ARTIFACTORY_PYTHON_PASSWORD}

workflows:
  version: 2
  build_test_push:
    jobs:
      # ... (other jobs)
      - publish_cli_package:
          context:
            - dockerization
          requires:
            - validate_code
          filters:
            branches:
              only: main
```

# Ecosystems — Detection, Update Commands & Registry Queries

## Detection order

Scan the repo root (and common subdirectory structures) for these indicator files:

| Indicator file(s) | Ecosystem | Build tool |
|---|---|---|
| `build.gradle` / `build.gradle.kts` | Java / Kotlin | Gradle |
| `pom.xml` | Java / Kotlin / Scala | Maven |
| `gradlew` + `gradle/wrapper/gradle-wrapper.properties` | Gradle wrapper itself | — |
| `package.json` | Node.js | npm / yarn / pnpm |
| `pyproject.toml` / `requirements.txt` / `Pipfile` | Python | pip / poetry / pipenv |
| `go.mod` | Go | Go modules |
| `*.csproj` / `*.sln` / `global.json` | .NET | dotnet CLI |
| `Gemfile` | Ruby | Bundler |
| `Cargo.toml` | Rust | Cargo |
| `composer.json` | PHP | Composer |
| `Dockerfile` / `*.dockerfile` | Container base image | Docker |
| `.github/workflows/*.yml` | GitHub Actions | gh CLI / REST API |

Multiple ecosystems can coexist. Detect all of them and handle each independently.

---

## Gradle (Java / Kotlin / Groovy)

### Detecting a dependency

```bash
# Grep across all build files
grep -r "<artifactId_or_groupId>" . --include="*.gradle" --include="*.gradle.kts" --include="gradle.properties" --include="libs.versions.toml"
```

### Version locations (priority order)

1. `gradle/libs.versions.toml` — version catalog (`[versions]` table)
2. `gradle.properties` — version variables (e.g. `springBootVersion=3.1.4`)
3. Inline in `build.gradle` / `build.gradle.kts`

### Upgrading Spring Boot (Gradle)

Edit the `plugins {}` block version or the version variable:
```groovy
// build.gradle
id 'org.springframework.boot' version '3.3.11'
```
```toml
# libs.versions.toml
spring-boot = "3.3.11"
```

### Upgrading Gradle wrapper

```bash
./gradlew wrapper --gradle-version=<target> --distribution-type=bin
# Verify
./gradlew --version
```

### Query Maven Central for available versions

```
GET https://search.maven.org/solrsearch/select?q=g:<groupId>+AND+a:<artifactId>&core=gav&rows=50&wt=json
```

Response: `.response.docs[].v` lists all versions. Filter to stable (no `-SNAPSHOT`, `-alpha`, `-beta`, `-rc`).

### Build & test

```bash
./gradlew build -x test   # compile + assemble
./gradlew test             # run tests
./gradlew :<module>:test   # single module
```

---

## Maven (Java / Kotlin)

Maven commands below are written `./mvnw`, as Gradle's are written `./gradlew`; fall back to `mvn` where the repo ships no wrapper.

### Version locations

1. `<properties>` in `pom.xml` (e.g. `<spring-boot.version>3.1.4</spring-boot.version>`)
2. `<dependencyManagement>` / `<pluginManagement>` sections
3. Inline `<version>` in `<dependency>` blocks

### Upgrading Spring Boot (Maven)

Update the parent POM version:
```xml
<parent>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-parent</artifactId>
  <version>3.3.11</version>
</parent>
```
Or the `spring-boot.version` property if using the BOM without a parent.

### Build & test

```bash
./mvnw package -DskipTests
./mvnw test
```

---

## npm / yarn / pnpm (Node.js)

**Install without install-time code** (`${CLAUDE_PLUGIN_ROOT}/references/install-time-code.md`): every install in this section, npm's, yarn's and pnpm's alike, skips the scripts a new release ships, and the agent names what it skipped.

### Detecting a package

```bash
grep '"<package>"' package.json
npm ls <package> 2>/dev/null | head -5
```

### Upgrading

```bash
npm install --ignore-scripts <package>@<version>   # direct dependency
npm install --ignore-scripts                       # refresh lock file
```

For transitive overrides:
```json
// package.json
"overrides": { "<package>": "<version>" }
```
then `npm install --ignore-scripts`.

### Querying npm registry

```
GET https://registry.npmjs.org/<package>
```
- `.dist-tags.latest` — latest stable
- `.versions` keys — all published versions

### Build & test

```bash
npm run build   # if build script exists
# `test-baseliner` (verify mode) is what verifies this suite, and it carries
# the watch carve-out. CI=true does NOT reach every watcher — not Karma,
# started directly or through a grunt/gulp task, and not `ng test` — so on
# those scripts the line below never returns, the per-suite bound truncates
# it, and the suite is recorded as a failed run. Run it by hand only where
# `scripts.test` REACHES neither of them -- not directly, and not through
# another npm script or a grunt/gulp task, which is the indirection the
# carve-out follows one level of. Otherwise let `test-baseliner` run the
# suite (dev-workflows:test-baseliner capture step 1 is where the carve-out
# and its replacement commands live).
# On a repository whose root `package.json` carries a `workspaces` field this
# line is the wrong one by hand too, and loudly: measured, it runs the ROOT's
# own `scripts.test` and no workspace's, or exits 1 on
# `npm error Missing script: "test"` where the root declares none. Run one
# `CI=true npm test --if-present --workspace <name>` per workspace instead,
# which is the division `test-baseliner` itself issues — where no `Makefile`
# `test` target drives that runner. Where one does, the wrapper rule is asked
# first, the agent folds rather than divides and runs `CI=true make test`, and
# so should you: the recipe is the project's pinned entry point (the same step).
CI=true npm test
```

---

## Python (pip / poetry / pipenv / uv)

**Install without install-time code** (`${CLAUDE_PLUGIN_ROOT}/references/install-time-code.md`): every install below — pip, pipenv and uv — skips the source builds a new release ships, and the agent names what it skipped; Poetry, PDM and Hatch install unchanged (`install-time-code.md`: not yet covered, and why).

### Detecting a package

```bash
grep -i "<package>" requirements.txt Pipfile pyproject.toml setup.cfg
```

### Upgrading

- **requirements.txt**: edit the pinned version, then `pip install --only-binary=:all: -r requirements.txt`
- **poetry**: `poetry add <package>@<version>` or edit `pyproject.toml` then `poetry lock` (`poetry lock --no-update` on Poetry 1) then `poetry install` — Poetry installs unchanged, its source builds included (`install-time-code.md`: not yet covered, and why)
- **uv** (a `uv.lock`): `uv add --no-build <package>==<version>`, or edit `pyproject.toml` then `uv lock --no-build` and `uv sync --no-build`; for the `pip` interface, `uv pip install --only-binary :all: -r requirements.txt`
- **pipenv**: `PIP_ONLY_BINARY=:all: pipenv install <package>==<version>`

### Querying PyPI

```
GET https://pypi.org/pypi/<package>/json
```
- `.info.version` — latest stable
- `.releases` keys — all versions

### Build & test

```bash
pytest           # or python -m pytest
python -m pytest tests/
```

---

## Go modules

### Detecting a module

```bash
grep "<module>" go.mod
```

### Upgrading

```bash
go get <module>@<version>
go mod tidy
```

### Querying Go proxy

```
GET https://proxy.golang.org/<module>/@v/list   # all known versions
GET https://proxy.golang.org/<module>/@latest   # latest
```

### Build & test

```bash
go build ./...
go test ./...
```

---

## .NET / NuGet

### Detecting a package

```bash
grep -r "<PackageName>" . --include="*.csproj"
```

### Upgrading

```bash
dotnet add package <PackageName> --version <version>
# Or edit <PackageReference Version="..."> directly
```

### Querying NuGet

```
GET https://api.nuget.org/v3-flatcontainer/<package_lower>/index.json
```
`.versions` — every published version in SemVer order, prereleases included, so the latest stable is the last entry with no `-` prerelease suffix (`8.0.8`, not a later `9.0.0-preview.7`).

### SDK / runtime version

Edit `global.json`:
```json
{ "sdk": { "version": "8.0.400" } }
```

### Build & test

```bash
dotnet build
dotnet test
```

---

## Ruby / Bundler

### Detecting a gem

```bash
grep "<gem>" Gemfile Gemfile.lock
```

### Upgrading

```bash
bundle update <gem>
# or edit Gemfile version constraint and run:
bundle install
```

### Querying RubyGems

```
GET https://rubygems.org/api/v1/versions/<gem>.json
```

### Build & test

```bash
bundle exec rspec
# or rake test
```

---

## Rust / Cargo

### Detecting a crate

```bash
grep "<crate>" Cargo.toml
```

### Upgrading

```bash
cargo update -p <crate> --precise <version>
# Or edit Cargo.toml version field
```

### Querying crates.io

```
GET https://crates.io/api/v1/crates/<crate>
```
`.crate.max_stable_version` — latest stable.

### Build & test

```bash
cargo build
cargo test
```

---

## PHP / Composer

### Detecting a package

```bash
grep -i '"<package>"' composer.json
composer show <package> 2>/dev/null | head -5
```

### Upgrading

**Install without install-time code** (`${CLAUDE_PLUGIN_ROOT}/references/install-time-code.md`): every Composer install, update or require carries `--no-scripts --no-plugins`, and the agent names what it skipped.

```bash
composer require --no-scripts --no-plugins <package>:<version>        # direct dependency, exact
composer require --no-scripts --no-plugins "<package>:^<version>"     # allow patch/minor updates
composer update --no-scripts --no-plugins <package>                   # update within constraint
```

Or edit `composer.json` manually and run:

```bash
composer update --no-scripts --no-plugins <package>
```

### Querying Packagist

```
GET https://packagist.org/packages/<vendor>/<package>.json
```
- `.package.versions` — all published versions (filter stable: no `dev-*`, `-alpha`, `-beta`, `-RC`)

### Build & test

```bash
composer install --no-scripts --no-plugins
vendor/bin/phpunit        # or php artisan test for Laravel
```

---

## Docker base images

### Detecting

```bash
grep "^FROM" Dockerfile
```

### Upgrading

Edit the `FROM` line. For official images, check Docker Hub tags:
```
GET https://hub.docker.com/v2/repositories/library/<image>/tags?page_size=50&ordering=last_updated
```

For non-library images: `https://hub.docker.com/v2/repositories/<org>/<image>/tags`

### Validation

```bash
docker build -t test-image . --no-cache
```

---

## GitHub Actions (`.github/workflows`)

### Detecting action references

Scan `uses:` lines:
```bash
grep -r "uses:" .github/workflows/
```

Pattern: `uses: owner/repo@ref` or `uses: owner/repo/subdir@ref`

### Resolving latest release

```bash
gh api repos/<owner>/<repo>/releases/latest --jq .tag_name
# Falls back to:
gh api repos/<owner>/<repo>/tags --jq '.[0].name'
```

Or via REST:
```
GET https://api.github.com/repos/<owner>/<repo>/releases/latest
```

### Updating

Replace `@oldref` with `@newref` in the workflow YAML file.

If pinned to a SHA (`uses: actions/checkout@abc1234`), also update the SHA to the **commit** at the new tag:
```bash
git ls-remote https://github.com/<owner>/<repo>.git 'refs/tags/<tag>' 'refs/tags/<tag>^{}' 2>/dev/null
```
Its standard error is discarded: a `url.<base>.insteadOf` setting can rewrite that URL into one carrying a credential, and where the server refuses it, git prints the credential it carries whole. What it prints on its standard output is ref lines alone; where it prints none, the call failed or the tag does not exist. Take the `refs/tags/<tag>^{}` line where it prints one: an annotated tag's own line carries the tag object's id, which is not a commit, and only the peeled `^{}` line carries the commit it points at. A lightweight tag prints only its own line, which is the commit.

### Validation

Validate YAML syntax after changes:
```bash
# If actionlint is available:
actionlint .github/workflows/*.yml
# Otherwise just check YAML parse:
python -c "import yaml, sys; [yaml.safe_load(open(f)) for f in sys.argv[1:]]" .github/workflows/*.yml
```

---

## Java runtime / JDK version

### Detection

Look for Java version declarations in:
- `build.gradle` / `build.gradle.kts`: `sourceCompatibility`, `targetCompatibility`, `java { toolchain { languageVersion } }`
- `pom.xml`: `<maven.compiler.source>`, `<maven.compiler.target>`, `<java.version>`
- `.java-version` (jenv), `.tool-versions` (asdf), `.sdkmanrc` (SDKMAN)
- `Dockerfile`: `FROM eclipse-temurin:XX` or `FROM amazoncorretto:XX`
- GitHub Actions: `java-version:` in `actions/setup-java` steps

### Upgrading

Update all version declarations consistently. When changing Java major version (e.g. 17 → 21):
- Update `sourceCompatibility` / `targetCompatibility` in build files
- Update `.sdkmanrc`, `.java-version`, `.tool-versions` if present
- Update `Dockerfile` base image tags
- Update `java-version` in GitHub Actions workflows
- Check for and resolve any deprecated APIs (run `./gradlew compileJava` or `./mvnw compile` and inspect warnings)

---

## Node.js runtime version

### Detection

- `package.json` `engines.node` field
- `.nvmrc`, `.node-version`, `.tool-versions`
- `Dockerfile` `FROM node:XX`
- GitHub Actions: `node-version:` in `actions/setup-node` steps

### Upgrading

Update all declarations consistently (same files as above).

---

## Spring Boot companion upgrades

When upgrading Spring Boot, also check and upgrade these companions to versions compatible with the new Spring Boot release:

| Companion | How to find compatible version |
|---|---|
| Spring Framework | Managed by Spring Boot BOM — usually no manual change needed |
| Hibernate | Check Spring Boot's `spring-boot-dependencies` BOM for the version it manages |
| Mockito | Check Spring Boot's test starter managed version |
| JUnit | Managed by Spring Boot |
| Flyway / Liquibase | May need explicit upgrade for major Spring Boot jumps |
| Spring Security | Major version jumps may require config changes |

Check the Spring Boot migration guide for the target version:
```
https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-<X.Y>-Migration-Guide
```

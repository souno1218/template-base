// 検査の設定。変えるには commit message に Quality-Ack が要る (tools/quality/guard.py)。
//
// - 整形: Spotless (google-java-format)
// - 命名と構造: Checkstyle (config/checkstyle/checkstyle.xml)
// - 冗長さと使っていないコード: PMD (config/pmd/ruleset.xml)
// - バグの型と null 安全: Error Prone と NullAway (コンパイルのときに止める)
// - テストとカバレッジ: JUnit と JaCoCo (変更した行のカバレッジは tools/quality/diff_coverage.py)
// - ミューテーションテスト: PIT (手で回す。変更した行に絞るのは tools/quality/mutation.py)

import net.ltgt.gradle.errorprone.CheckSeverity
import net.ltgt.gradle.errorprone.errorprone

plugins {
    java
    checkstyle
    pmd
    jacoco
    id("com.diffplug.spotless")
    id("net.ltgt.errorprone")
    id("info.solidsoft.pitest")
}

repositories {
    mavenCentral()
}

java {
    toolchain {
        languageVersion = JavaLanguageVersion.of(21)
    }
}

dependencies {
    errorprone("com.google.errorprone:error_prone_core:2.53.0")
    errorprone("com.uber.nullaway:nullaway:0.14.4")
    // @NullMarked を付けたパッケージを NullAway が検査する
    implementation("org.jspecify:jspecify:1.0.1")

    testImplementation(platform("org.junit:junit-bom:6.1.3"))
    testImplementation("org.junit.jupiter:junit-jupiter")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
    // 依存の向きの検査 (src/test/java/.../ArchitectureTest.java)
    testImplementation("com.tngtech.archunit:archunit-junit5:1.5.1")
    // property-based テスト (@Property・@ForAll)。JUnit と同じく、./gradlew test で回る
    testImplementation("net.jqwik:jqwik:1.10.2")
}

tasks.withType<JavaCompile>().configureEach {
    options.encoding = "UTF-8"
    // 警告をすべて出し、警告があればコンパイルを止める
    options.compilerArgs.addAll(listOf("-Xlint:all", "-Werror"))
    options.errorprone {
        disableWarningsInGeneratedCode = true
        check("NullAway", CheckSeverity.ERROR)
        option("NullAway:OnlyNullMarked", "true")
    }
}

spotless {
    java {
        googleJavaFormat("2.0.0")
        removeUnusedImports()
    }
}

checkstyle {
    toolVersion = "14.5.0"
    configFile = rootProject.file("config/checkstyle/checkstyle.xml")
    maxWarnings = 0
}

pmd {
    toolVersion = "7.30.0"
    ruleSets = emptyList()
    ruleSetFiles = rootProject.files("config/pmd/ruleset.xml")
    isConsoleOutput = true
}

tasks.test {
    useJUnitPlatform()
    finalizedBy(tasks.jacocoTestReport)
}

pitest {
    pitestVersion = "1.30.2"
    junit5PluginVersion = "1.2.3"
    // 変異させるクラス。tools/quality/mutation.py は、変更したクラスだけを -PmutationTargets で渡す
    targetClasses =
        providers.gradleProperty("mutationTargets").map { it.split(",") }.orElse(listOf("${project.group}.*"))
    excludedTestClasses = listOf("*ArchitectureTest")
    outputFormats = listOf("XML")
    timestampedReports = false
    // 生き残った変異があっても止めない (判定は tools/quality/mutation.py がする)
    mutationThreshold = 0
}

tasks.jacocoTestReport {
    dependsOn(tasks.test)
    reports {
        // tools/quality/diff_coverage.py が読む
        xml.required = true
        html.required = false
    }
}

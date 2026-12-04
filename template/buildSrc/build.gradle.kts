plugins {
    `kotlin-dsl`
}

repositories {
    gradlePluginPortal()
}

dependencies {
    implementation("com.diffplug.spotless:spotless-plugin-gradle:8.12.0")
    implementation("net.ltgt.gradle:gradle-errorprone-plugin:5.2.0")
    implementation("info.solidsoft.gradle.pitest:gradle-pitest-plugin:1.19.0")
}

package com.example.shroud.utils

internal fun <E> Set<E>.addOrRemove(element: E): Set<E> {
    return this.toMutableSet().apply {
        if (!add(element)) {
            remove(element)
        }
    }.toSet()
}

internal fun <E> List<E>.addUnique(element: E): List<E> {
    return this.toMutableList().apply {
        if (!contains(element)) {
            add(element)
        }
    }.toList()
}
<template>
  <div id="app">
    <Toaster
      position="top-right"
      rich-colors
      close-button
      :toast-options="{ style: { fontFamily: 'var(--fl-font)' } }"
    />
    <router-view v-slot="{ Component, route }">
      <Transition :name="transitionName" mode="out-in" @after-leave="onAfterLeave">
        <component :is="Component" :key="route.path" />
      </Transition>
    </router-view>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { Toaster } from 'vue-sonner'

const route = useRoute()
const transitionName = ref('fl-public-forward')

const publicOrder = {
  '/': 0,
  '/signin': 1,
  '/register': 2
}

const isPublicPath = (path) => Object.prototype.hasOwnProperty.call(publicOrder, path)

watch(
  () => route.path,
  (toPath, fromPath) => {
    if (!fromPath) {
      transitionName.value = 'fl-route-fade'
      return
    }
    if (isPublicPath(toPath) && isPublicPath(fromPath)) {
      transitionName.value =
        publicOrder[toPath] >= publicOrder[fromPath]
          ? 'fl-public-forward'
          : 'fl-public-back'
    } else {
      transitionName.value = 'fl-route-fade'
    }
  }
)

const onAfterLeave = () => {
  if (!route.hash) {
    window.scrollTo({ top: 0, behavior: 'instant' })
  }
}
</script>

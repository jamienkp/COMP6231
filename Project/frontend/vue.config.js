// frontend/vue.config.js
const { defineConfig } = require('@vue/cli-service')
const path = require('path')  // Add this import

module.exports = defineConfig({
  devServer: {
    port: 3000
  },
  css: {
    loaderOptions: {
      // postcss: {
      //   plugins: [
      //     require('tailwindcss'),
      //     require('autoprefixer')
      //   ]
      // },
      scss: {
        additionalData: `@use "tailwindcss/base"; @use "tailwindcss/components"; @use "tailwindcss/utilities";`
      }
    }
  },
  configureWebpack: {
    resolve: {
      alias: {
        '@': path.resolve(__dirname, 'src')  // Fixed path import
      }
    }
  },
  lintOnSave: true,
  // ADD THIS SECTION to disable the rule:
  chainWebpack: config => {
    config.module
      .rule('vue')
      .use('vue-loader')
      .tap(options => ({
        ...options,
        compilerOptions: {
          ...options.compilerOptions,
          isCustomElement: tag => tag.startsWith('ion-')
        }
      }))
  },
  // eslint: {
  //   rules: {
  //     'vue/multi-word-component-names': 'off'
  //   }
  // }
})

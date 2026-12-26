/** @type {import('stylelint').Config} */
export default {
  rules: {
    'selector-class-pattern': [
      '^(?:(?:is|has)-[a-z0-9]+(?:-[a-z0-9]+)*|sr-only|(?![a-z]-)[a-z][a-z0-9-]*(?:__[a-z0-9]+(?:-[a-z0-9]+)*)?(?:--[a-z0-9]+(?:-[a-z0-9]+)*)?)$',
      {
        message:
          'Expected BEM (block, block__element, block--modifier) or state class (is-*, has-*) without legacy single-letter prefixes',
      },
    ],
    'keyframes-name-pattern': [
      '^rsk-[a-z0-9]+(?:-[a-z0-9]+)*$',
      {
        message: 'Expected keyframes name to use the rsk-* kebab-case prefix',
      },
    ],
    'custom-property-pattern': [
      '^[a-z][a-z0-9-]*$',
      {
        message: 'Expected custom property name in lowercase kebab-case',
      },
    ],
    'selector-max-id': 0,
  },
};

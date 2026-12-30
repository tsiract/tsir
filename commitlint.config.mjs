// Commitlint configuration used by the commit-msg git hook.
// The rules are defined inline so the hook works without extra packages.
export default {
	extends: [],
	rules: {
		'type-enum': [
			2,
			'always',
			[
				'build',
				'chore',
				'ci',
				'docs',
				'feat',
				'fix',
				'perf',
				'refactor',
				'revert',
				'style',
				'test'
			]
		],
		'type-empty': [2, 'never'],
		'type-case': [2, 'always', 'lower-case'],
		'scope-empty': [2, 'never'],
		'scope-case': [2, 'always', 'lower-case'],
		'subject-empty': [2, 'never'],
		'subject-full-stop': [2, 'never', '.'],
		'header-max-length': [2, 'always', 100],
		'body-leading-blank': [1, 'always']
	}
};

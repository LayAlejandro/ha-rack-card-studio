// Save locally, then reference the module in a Panel's javascript action.
// action02 must be a different action from the one invoking this module.
export default ({panel}) => {
  panel.dispatchEvent(new CustomEvent('rcs-action', {
    detail: {action_id: 'action02'}
  }));
};
